# JobPilot India

Independent India-only job discovery and application workspace for entry-level legal, IP/technology law, LegalTech, compliance and selected technology-adjacent roles.

## Quick start
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m jobpilot_india scout
python -m jobpilot_india report
```

Import vacancies found manually:
```bash
python -m jobpilot_india import-csv examples/jobs_template.csv
```

Edit `config/settings.yaml` to add RSS/Atom feeds that permit automated access. Many Indian job boards do not offer public feeds; use CSV import for roles found on portals. The scout does not bypass logins, CAPTCHAs, paywalls or anti-bot controls.

The candidate profile is deliberately conservative: law graduate, no professional legal experience stated, interested in IP/technology law, LegalTech, compliance and selected IT roles. Add verified facts only in `config/profile.yaml`.

Commands: `scout`, `report`, `status`, `import-csv PATH`, `update-status ID STATUS`.

All records are stored locally in SQLite. Review every vacancy on the employer's own careers page. The tool does not auto-apply or send emails. Never commit your CV, credentials, database or personal contact details to a public repository.
