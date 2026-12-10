# JobPilot India v2.0

A local-first job discovery and application-tracking workflow for India-focused early-career legal, IP/technology law, LegalTech, compliance and selected technology-adjacent roles.

## Run the web app

\`\`\`bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
\`\`\`

The app opens in your browser (normally at http://localhost:8501).

## App features
- Dashboard with saved-job, new-role, active-application and interview counts.
- Ranked vacancy shortlist.
- CSV vacancy import and a downloadable CSV header template.
- Feed scout button for RSS/Atom feeds enabled in \`config/settings.yaml\`.
- Application tracker with status changes and notes.
- Application Workspace: paste a job description and CV to create a requirement evidence matrix, surface CV text for review, draft a cover-letter framework and prepare interview questions.
- CSV exports and Markdown report generation.

The Application Workspace uses local text analysis only: keyword overlap is a review aid, not an automated hiring decision. It does not invent candidate facts, verify claims, or submit applications. Review and edit every generated draft before use.

## CLI commands

\`\`\`bash
python -m jobpilot_india scout
python -m jobpilot_india report
python -m jobpilot_india status
python -m jobpilot_india import-csv examples/jobs_template.csv
python -m jobpilot_india update-status 1 applied
python -m jobpilot_india note 1 "Follow up next week"
\`\`\`

## Matching and safeguards
- Weighted matching across five configured role families.
- India-only filtering uses the vacancy's stated location, not an incidental mention of India in its description.
- URL-normalised duplicate fingerprints ignore fragments and common tracking parameters.
- Early-career experience ceiling and seniority checks.
- Evidence-led application prompts that prohibit invented credentials or experience.

## Configure sources and profile
- Edit \`config/settings.yaml\` to add RSS/Atom feeds that permit automated access. Keep feeds disabled until you have checked their terms and location fields.
- Edit \`config/profile.yaml\` and add only verified candidate facts.
- Use \`prompts/application_brief.md\` with a current CV and a specific vacancy for assisted tailoring.

Many Indian job portals do not provide public feeds. Use manual CSV import where necessary. The scout does not bypass logins, CAPTCHAs, paywalls or anti-bot controls. It does not submit applications, send emails, or guarantee that vacancies are still open. Verify every vacancy on the employer's own careers page.

All records are stored locally in SQLite under \`data/\`; generated reports are written under \`output/\`. These folders are ignored by Git. Never commit a CV, credentials, database or personal contact details to a public repository.
