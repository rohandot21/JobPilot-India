"""Evidence-led vacancy analysis helpers. No generative claims or external API calls."""
import re

STOPWORDS = {
    "about", "across", "after", "also", "and", "are", "being", "both", "can",
    "candidate", "company", " demonstrable", "does", "each", "either", "employer",
    "for", "from", "have", "into", "is", "its", "job", "knowledge", "looking",
    "must", "our", "role", "shall", "should", "such", "that", "the", "their",
    "this", "through", "with", "will", "within", "work", "you", "your",
}

def _terms(text):
    return {
        token for token in re.findall(r"[a-z][a-z0-9+#.-]{2,}", (text or "").lower())
        if token not in STOPWORDS and not token.isdigit()
    }


def extract_requirements(job_description, limit=18):
    """Extract requirement-like lines/sentences from the supplied advert."""
    raw_lines = [re.sub(r"^\s*(?:[-*•]|\d+[.)])\s*", "", x).strip()
                 for x in (job_description or "").splitlines()]
    candidates = []
    for line in raw_lines:
        if len(line) >= 22 and re.search(
            r"\b(required|requirement|essential|must have|must be|experience|knowledge|"
            r"skills?|ability|proficient|qualification|degree|familiarity|preferred|"
            r"desirable|responsibilit|manage|draft|review|support|assist)\b",
            line, re.I
        ):
            candidates.append(line)
    if not candidates:
        sentences = re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", job_description or ""))
        candidates = [s.strip() for s in sentences if len(s.strip()) >= 35 and
                      re.search(r"\b(required|essential|experience|knowledge|skills?|ability|"
                                r"qualification|degree|familiarity|responsibilit)\b", s, re.I)]
    unique = []
    seen = set()
    for item in candidates:
        key = re.sub(r"\W+", "", item.lower())
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique[:limit]


def analyse_application(job_description, cv_text):
    """Compare advert requirements with text explicitly present in the supplied CV."""
    cv = cv_text or ""
    requirements = extract_requirements(job_description)
    cv_terms = _terms(cv)
    matrix = []
    for requirement in requirements:
        terms = _terms(requirement)
        matched = sorted(terms & cv_terms)
        ratio = len(matched) / max(1, len(terms))
        if ratio >= 0.45 and len(matched) >= 2:
            status = "Some evidence found"
        elif matched:
            status = "Possible evidence — verify context"
        else:
            status = "No clear CV evidence"
        matrix.append({
            "Requirement": requirement,
            "Assessment": status,
            "CV terms found": ", ".join(matched[:12]) if matched else "—",
        })
    evidence_lines = [line.strip(" •\t-") for line in cv.splitlines()
                      if len(line.strip()) >= 35]
    evidence_lines = evidence_lines[:8]
    return {
        "requirements": matrix,
        "evidence_lines": evidence_lines,
        "requirement_count": len(requirements),
        "cv_provided": bool(cv.strip()),
    }


def build_cover_letter_framework(company, role, evidence_lines):
    """Create a fill-in framework; evidence excerpts are copied verbatim from the CV."""
    company = (company or "").strip() or "[Company]"
    role = (role or "").strip() or "[Role title]"
    evidence = "\n".join(f"- {line}" for line in evidence_lines[:3]) or "- [Insert a verified example from your CV]"
    return f"""[Your name]
[Email] | [Phone] | [Location]

[Date]

Hiring Manager
{company}

**Re: Application for {role}**

Dear Hiring Manager,

I am applying for the {role} position at {company}. I am interested in this opportunity because it aligns with my stated interest in the work described in the vacancy. I would welcome the opportunity to explain how my verified education and experience relate to the role.

The following points are drawn from the CV text supplied for this assessment. Please retain only those that accurately represent your experience and are relevant to this vacancy:

{evidence}

I understand that the position calls for the requirements set out in the advert. I would be pleased to discuss the areas where my background is relevant and be transparent about any areas in which I would need further training or experience.

Thank you for considering my application. I look forward to the opportunity to discuss my suitability.

Yours faithfully,
[Your name]

---
**Before sending:** replace every placeholder, verify each statement against your CV, and remove any evidence bullet that is not relevant. This is a framework, not a claim that every requirement is met.
"""


def interview_questions(requirements):
    prompts = [
        "Walk me through your background and explain why this role is the next step for you.",
        "Which part of the employer's work interests you most, and what have you done to understand it?",
        "Tell me about a time you researched a complex issue and communicated the result clearly.",
        "Describe a situation where you had to manage competing deadlines accurately.",
        "Which requirement in this advert would be your biggest learning curve, and how would you close that gap?",
    ]
    if requirements:
        focus = requirements[0]["Requirement"]
        prompts[1] = f"How does your verified background relate to this requirement: {focus}"
    return prompts
