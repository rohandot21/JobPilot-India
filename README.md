# JobPilot India v2.0

A local-first job discovery and application-tracking workflow for India-focused early-career legal, IP/technology law, LegalTech, compliance and selected technology-adjacent roles.

## What's new in v2.0
- Weighted matching across five role families, with title relevance and early-career seniority checks.
- India-only filtering based on the vacancy's actual location field (not incidental mentions of India in the advert).
- URL-normalised duplicate fingerprints that ignore fragments and common tracking parameters.
- Local SQLite application tracking with statuses and editable notes.
- Ranked CSV and Markdown vacancy reports, including status and notes.
- RSS/Atom feed ingestion with explicit location fields and feed-level error reporting.
- Stronger application-tailoring prompts that require evidence, flag gaps and prohibit invented credentials or experience.

## Quick start
\`\`\`bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m jobpilot_india scout
python -m jobpilot_india report
\`\`\`

## Import vacancies
Fill in \`examples/jobs_template.csv\` with vacancies you have checked:
\`\`\`bash
python -m jobpilot_india import-csv examples/jobs_template.csv
\`\`\`
The location column must identify an India location or explicitly say Remote - India / Remote, India. A mention of India in the job description is not enough.

## Track applications
\`\`\`bash
python -m jobpilot_india status
python -m jobpilot_india update-status 1 applied
python -m jobpilot_india note 1 "Recruiter contacted; follow up next week"
python -m jobpilot_india report
\`\`\`
Allowed statuses: interested, applied, interview, rejected, offer, closed, skipped.

## Configure sources and profile
- Edit \`config/settings.yaml\` to add RSS/Atom feeds that permit automated access. Keep feeds disabled until you have checked their terms and location fields.
- Edit \`config/profile.yaml\` and add only verified candidate facts.
- Use \`prompts/application_brief.md\` with a current CV and a specific vacancy for assisted tailoring.

Many Indian job portals do not provide public feeds. Use manual CSV import where necessary. The scout does not bypass logins, CAPTCHAs, paywalls or anti-bot controls. It does not submit applications, send emails, or guarantee that vacancies are still open. Verify every vacancy on the employer's own careers page.

All records are stored locally in SQLite under \`data/\`; generated reports are written under \`output/\`. These folders are ignored by Git. Never commit a CV, credentials, database or personal contact details to a public repository.
