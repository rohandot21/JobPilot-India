from pathlib import Path
from datetime import datetime, timezone, timedelta
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
import csv
import hashlib
import html
import re
import sqlite3

import feedparser
import yaml
from dateutil import parser as dateparser

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "jobpilot_india.sqlite3"
OUT = ROOT / "output"
TRACKING_PARAMS = {"fbclid", "gclid", "mc_cid", "mc_eid", "ref", "source"}


def load_yaml(path):
    with open(ROOT / path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS jobs (
      id INTEGER PRIMARY KEY, fingerprint TEXT UNIQUE, title TEXT, company TEXT,
      location TEXT, url TEXT, description TEXT, posted_at TEXT, source TEXT,
      family TEXT, score REAL, reasons TEXT, status TEXT DEFAULT 'new',
      notes TEXT DEFAULT '', created_at TEXT)""")
    # Migrate databases created by earlier JobPilot versions.
    columns = {row["name"] for row in c.execute("PRAGMA table_info(jobs)")}
    if "notes" not in columns:
        c.execute("ALTER TABLE jobs ADD COLUMN notes TEXT DEFAULT ''")
    c.commit()
    return c


def clean(value):
    value = html.unescape(re.sub(r"<[^>]+>", " ", str(value or "")))
    return re.sub(r"\s+", " ", value).strip()


def normalize_url(url):
    """Remove fragments and common tracking parameters for stable deduplication."""
    raw = clean(url)
    if not raw:
        return ""
    parts = urlsplit(raw)
    scheme = (parts.scheme or "https").lower()
    host = parts.netloc.lower()
    path = re.sub(r"/+", "/", parts.path or "/").rstrip("/") or "/"
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS]
    query.sort()
    return urlunsplit((scheme, host, path, urlencode(query, doseq=True), ""))


def fingerprint(title, company, url):
    raw = "|".join([clean(title).casefold(), clean(company).casefold(),
                    normalize_url(url)])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def india_check(location, title="", description="", cfg=None):
    """Use the vacancy's stated location only; never infer India from advert text."""
    cfg = cfg or load_yaml("config/settings.yaml")
    loc = clean(location).casefold()
    if not loc:
        return False
    if any(clean(x).casefold() in loc for x in cfg.get("exclude_locations", [])):
        return False
    allowed = [clean(x).casefold() for x in cfg.get("india_locations", ["India"])]
    return any(x and (x in loc) for x in allowed)


def score_job(title, description, cfg):
    """Weighted relevance score across the five configured role families."""
    title_text = clean(title).casefold()
    text = (title_text + " " + clean(description).casefold()).strip()
    best_family, best_score, best_reasons = "other", 0.0, []
    for family, spec in cfg["role_families"].items():
        keywords = spec.get("keywords", [])
        hits = [k for k in keywords if clean(k).casefold() in text]
        if not hits:
            continue
        title_hits = [k for k in hits if clean(k).casefold() in title_text]
        weight = float(spec.get("weight", 1.0))
        raw = (len(hits) * 15 + len(title_hits) * 8) * weight
        score = min(100.0, round(raw, 1))
        if score > best_score:
            best_family, best_score = family, score
            best_reasons = [f"Keyword: {k}" for k in hits]
    exp = re.search(r"\b(\d+)\s*(?:\+?\s*)?(?:years?|yrs?)\s+(?:of\s+)?experience\b", text)
    if exp and int(exp.group(1)) > int(cfg.get("max_experience_years", 2)):
        return best_family, 0.0, ["Experience requirement exceeds configured ceiling"]
    senior_terms = ("senior ", "lead ", "head of ", "principal ", "director ")
    if any(term in title_text for term in senior_terms):
        return best_family, 0.0, ["Role appears above the configured early-career level"]
    return best_family, best_score, best_reasons


def parse_date(entry):
    raw = entry.get("published") or entry.get("updated") or ""
    if not raw:
        return ""
    try:
        dt = dateparser.parse(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()
    except (TypeError, ValueError, OverflowError):
        return ""


def save_job(c, item, cfg):
    title, company = clean(item.get("title")), clean(item.get("company"))
    location, url = clean(item.get("location")), normalize_url(item.get("url"))
    desc = clean(item.get("description"))
    if not title or not company or not url or not india_check(location, cfg=cfg):
        return False
    family, score, reasons = score_job(title, desc, cfg)
    if score <= 0:
        return False
    posted = clean(item.get("posted_at"))
    if posted:
        try:
            dt = dateparser.parse(posted)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            if dt < datetime.now(timezone.utc) - timedelta(days=int(cfg["lookback_days"])):
                return False
        except (TypeError, ValueError, OverflowError):
            pass
    try:
        c.execute("""INSERT INTO jobs
          (fingerprint,title,company,location,url,description,posted_at,source,
           family,score,reasons,created_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
          (fingerprint(title, company, url), title, company, location, url,
           desc, posted, clean(item.get("source")) or "manual", family, score,
           "; ".join(reasons), datetime.now(timezone.utc).isoformat()))
        return True
    except sqlite3.IntegrityError:
        return False


def scout():
    cfg = load_yaml("config/settings.yaml")
    c = connect()
    added, errors = 0, []
    for src in cfg.get("sources", []):
        if not src.get("enabled"):
            continue
        try:
            feed = feedparser.parse(src["url"])
            if getattr(feed, "bozo", False) and not feed.entries:
                raise ValueError(str(feed.bozo_exception))
            for entry in feed.entries:
                desc = clean(entry.get("summary") or entry.get("description") or "")
                location = clean(entry.get("location") or entry.get("job_location") or "")
                # Do not guess a country from arbitrary body text. Feeds must expose a location.
                item = {
                    "title": clean(entry.get("title")),
                    "company": clean(entry.get("company") or entry.get("author") or src["name"]),
                    "location": location,
                    "url": entry.get("link", ""),
                    "description": desc,
                    "posted_at": parse_date(entry),
                    "source": src["name"],
                }
                added += int(save_job(c, item, cfg))
        except Exception as exc:
            errors.append(f"{src.get('name', 'Feed')}: {exc}")
    c.commit()
    c.close()
    message = f"Scout complete. Added {added} new India matches. Feed errors: {len(errors)}"
    return message + (("\n" + "\n".join(errors)) if errors else "")


def import_csv(path):
    cfg = load_yaml("config/settings.yaml")
    c = connect()
    count = 0
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            count += int(save_job(c, row, cfg))
    c.commit()
    c.close()
    return f"Imported {count} new India matches."


def add_note(job_id, note):
    c = connect()
    cur = c.execute("UPDATE jobs SET notes=? WHERE id=?", (clean(note), job_id))
    c.commit()
    c.close()
    return "Note saved." if cur.rowcount else "Job ID not found."


def report():
    c = connect()
    rows = c.execute("SELECT * FROM jobs ORDER BY score DESC, posted_at DESC, id DESC").fetchall()
    OUT.mkdir(exist_ok=True)
    columns = ["id", "title", "company", "location", "url", "posted_at",
               "family", "score", "reasons", "status", "notes", "source"]
    with open(OUT / "india_jobs.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row[key] for key in columns})
    with open(OUT / "digest.md", "w", encoding="utf-8") as f:
        f.write("# JobPilot India — ranked vacancies\n\n")
        if not rows:
            f.write("No matching roles yet. Enable permitted RSS/Atom feeds or import vacancies using the CSV template.\n")
        for row in rows:
            f.write(f"## {row['score']}/100 — {row['title']} at {row['company']}\n\n")
            f.write(f"- Location: {row['location']}\n- Role family: {row['family']}\n")
            f.write(f"- Posted: {row['posted_at'] or 'Not supplied'}\n")
            f.write(f"- Status: {row['status']}\n- Match signals: {row['reasons']}\n")
            f.write(f"- Notes: {row['notes'] or '—'}\n- Source: {row['source']}\n")
            f.write(f"- Apply/check: {row['url']}\n\n")
    c.close()
    return f"Reports written for {len(rows)} records: output/india_jobs.csv and output/digest.md"


def status():
    c = connect()
    rows = c.execute("SELECT status, COUNT(*) AS n FROM jobs GROUP BY status ORDER BY status").fetchall()
    c.close()
    return " | ".join(f"{row['status']}: {row['n']}" for row in rows) or "No jobs saved yet."


def update_status(job_id, new_status):
    allowed = {"interested", "applied", "interview", "rejected", "offer", "closed", "skipped"}
    new_status = clean(new_status).casefold()
    if new_status not in allowed:
        return f"Invalid status. Choose: {', '.join(sorted(allowed))}"
    c = connect()
    cur = c.execute("UPDATE jobs SET status=? WHERE id=?", (new_status, job_id))
    c.commit()
    c.close()
    return "Status updated." if cur.rowcount else "Job ID not found."
