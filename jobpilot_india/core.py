from pathlib import Path
from datetime import datetime, timezone, timedelta
import csv, hashlib, re, sqlite3
import feedparser, yaml
from dateutil import parser as dateparser

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "jobpilot_india.sqlite3"
OUT = ROOT / "output"

def load_yaml(path):
    with open(ROOT / path, encoding="utf-8") as f:
        return yaml.safe_load(f)

def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS jobs (
      id INTEGER PRIMARY KEY, fingerprint TEXT UNIQUE, title TEXT, company TEXT,
      location TEXT, url TEXT, description TEXT, posted_at TEXT, source TEXT,
      family TEXT, score REAL, reasons TEXT, status TEXT DEFAULT 'new', created_at TEXT)""")
    c.commit(); return c

def clean(s):
    return re.sub(r"\\s+", " ", str(s or "")).strip()

def fingerprint(title, company, url):
    raw = "|".join([clean(title).lower(), clean(company).lower(), clean(url).lower()])
    return hashlib.sha256(raw.encode()).hexdigest()

def india_check(location, title, description, cfg):
    text = " ".join([location, title, description]).lower()
    if any(x.lower() in text for x in cfg.get("exclude_locations", [])):
        return False
    loc = clean(location).lower()
    return bool(loc) and any(x.lower() in loc for x in cfg.get("india_locations", ["India"]))

def score_job(title, description, cfg):
    text = (title + " " + description).lower()
    best_family, best_score, reasons = "other", 0.0, []
    for family, spec in cfg["role_families"].items():
        hits = [k for k in spec["keywords"] if k.lower() in text]
        score = min(100, len(hits) * 22) * float(spec.get("weight", 1))
        if score > best_score:
            best_family, best_score, reasons = family, score, hits
    exp = re.search(r"(\\d+)\\s*(?:\\+?\\s*)?(?:years|year|yrs)\\s+(?:of\\s+)?experience", text)
    if exp and int(exp.group(1)) > int(cfg.get("max_experience_years", 2)):
        return best_family, 0, ["experience requirement exceeds configured ceiling"]
    return best_family, min(100, round(best_score, 1)), reasons

def parse_date(entry):
    raw = entry.get("published") or entry.get("updated") or ""
    if not raw: return ""
    try: return dateparser.parse(raw).astimezone(timezone.utc).isoformat()
    except Exception: return ""

def save_job(c, item, cfg):
    title, company = clean(item.get("title")), clean(item.get("company"))
    location, url = clean(item.get("location")), clean(item.get("url"))
    desc = clean(item.get("description"))
    if not title or not company or not url or not india_check(location, title, desc, cfg):
        return False
    family, score, reasons = score_job(title, desc, cfg)
    if score <= 0: return False
    posted = item.get("posted_at", "")
    if posted:
        try:
            dt = dateparser.parse(posted)
            if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
            if dt < datetime.now(timezone.utc) - timedelta(days=int(cfg["lookback_days"])):
                return False
        except Exception: pass
    try:
        c.execute("""INSERT INTO jobs(fingerprint,title,company,location,url,description,posted_at,source,family,score,reasons,created_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
        (fingerprint(title,company,url),title,company,location,url,desc,posted,item.get("source","manual"),family,score,", ".join(reasons),datetime.now(timezone.utc).isoformat()))
        return True
    except sqlite3.IntegrityError:
        return False

def scout():
    cfg=load_yaml("config/settings.yaml"); c=connect(); added=0; errors=[]
    for src in cfg.get("sources", []):
        if not src.get("enabled"): continue
        try:
            feed=feedparser.parse(src["url"])
            if getattr(feed,"bozo",False) and not feed.entries: raise ValueError(str(feed.bozo_exception))
            for e in feed.entries:
                desc=clean(re.sub("<[^>]+>"," ",e.get("summary","")))
                title=clean(e.get("title"))
                loc=clean(e.get("location") or e.get("job_location") or "")
                if not loc:
                    m=re.search(r"\\b(India|Bengaluru|Bangalore|Mumbai|Pune|Hyderabad|Chennai|Delhi|Noida|Gurugram|Remote)\\b",title+" "+desc,re.I)
                    loc=m.group(0) if m else ""
                item=dict(title=title,company=clean(e.get("author") or src["name"]),location=loc,url=e.get("link",""),description=desc,posted_at=parse_date(e),source=src["name"])
                added += int(save_job(c,item,cfg))
        except Exception as ex: errors.append(f"{src.get('name')}: {ex}")
    c.commit(); c.close()
    return f"Scout complete. Added {added} new India matches. Feed errors: {len(errors)}" + (("\\n"+"\\n".join(errors)) if errors else "")

def import_csv(path):
    cfg=load_yaml("config/settings.yaml"); c=connect(); n=0
    with open(path,newline="",encoding="utf-8-sig") as f:
        for row in csv.DictReader(f): n += int(save_job(c,row,cfg))
    c.commit(); c.close(); return f"Imported {n} new India matches."

def report():
    c=connect(); rows=c.execute("SELECT * FROM jobs ORDER BY score DESC, posted_at DESC").fetchall(); OUT.mkdir(exist_ok=True)
    cols=["id","title","company","location","url","posted_at","family","score","reasons","status","source"]
    with open(OUT/"india_jobs.csv","w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=cols); w.writeheader()
        for r in rows: w.writerow({k:r[k] for k in cols})
    with open(OUT/"digest.md","w",encoding="utf-8") as f:
        f.write("# JobPilot India — ranked vacancies\\n\\n")
        if not rows: f.write("No matching roles yet. Configure permitted RSS feeds or import roles from the CSV template.\\n")
        for r in rows:
            f.write(f"## {r['score']}/100 — {r['title']} at {r['company']}\\n\\n")
            f.write(f"- Location: {r['location']}\\n- Family: {r['family']}\\n- Posted: {r['posted_at'] or 'Not supplied'}\\n- Status: {r['status']}\\n- Match signals: {r['reasons']}\\n- Source: {r['source']}\\n- Apply/check: {r['url']}\\n\\n")
    c.close(); return f"Report written for {len(rows)} records."

def status():
    c=connect(); rows=c.execute("SELECT status,COUNT(*) n FROM jobs GROUP BY status").fetchall(); c.close()
    return " | ".join(f"{r['status']}: {r['n']}" for r in rows) or "No jobs saved yet."

def update_status(job_id,new_status):
    allowed={"interested","applied","interview","rejected","offer","closed","skipped"}
    if new_status not in allowed: return f"Invalid status. Choose: {', '.join(sorted(allowed))}"
    c=connect(); cur=c.execute("UPDATE jobs SET status=? WHERE id=?",(new_status,job_id)); c.commit(); c.close()
    return "Status updated." if cur.rowcount else "Job ID not found."
