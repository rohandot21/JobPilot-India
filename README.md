# JobPilot India v2.0

A local-first job discovery and application-tracking workflow for early-career legal, IP/technology law, LegalTech, compliance and selected technology-adjacent roles.

## Browser app (quickest way to use JobPilot)

Deployment workflow can be re-run from the Actions tab after enabling GitHub Pages.

The standalone browser app is in `web/index.html`. It works on desktop and mobile and does not require Python or an account.

### Publish it with GitHub Pages

1. Open the repository's **Settings → Pages**.
2. Under **Build and deployment → Source**, choose **GitHub Actions**.
3. Open the **Actions** tab and run **Deploy JobPilot browser app** (or push a change to the `jobpilot-v2` branch).
4. When the workflow completes, open the Pages URL shown in the workflow deployment. It will normally be `https://rohandot21.github.io/JobPilot-India/`.

The browser app includes a live vacancy-search workspace, saved vacancy list, application tracker, CV/job-description keyword comparison, editable cover-letter starter, candidate profile and CSV/JSON backups.

### Live vacancy search

- The browser app automatically starts an India vacancy search when opened, using its India public feed and CV-targeted legal, contracts, IP and compliance role queries.
- Eligible matches are ranked against the candidate profile and automatically added to Saved Vacancies, with duplicate detection. The user can still run another search manually.
- Each saved vacancy is marked as new for review; JobPilot does not submit applications automatically.
- Search results are limited to the connected public feed and are not a complete index of Indian vacancies. Match scores are keyword-based relevance estimates, not hiring probabilities or eligibility decisions.
- Automatic discovery runs while the browser app is opened; it is not a continuously running background service. Saved data remains in that browser's local storage and does not automatically sync between devices. Export a JSON backup regularly.

## Python / Streamlit workflow

The fuller local workflow remains available:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser (normally at http://localhost:8501).

Features include a dashboard, ranked India vacancy shortlist, CSV vacancy import, configured RSS/Atom feed scout, application tracker, application workspace, interview question prompts, CSV exports and Markdown reports.

## CLI commands

```bash
python -m jobpilot_india scout
python -m jobpilot_india report
python -m jobpilot_india status
python -m jobpilot_india import-csv examples/jobs_template.csv
python -m jobpilot_india update-status 1 applied
python -m jobpilot_india note 1 "Follow up next week"
```

## Configure sources and profile

- Edit `config/settings.yaml` to add RSS/Atom feeds that permit automated access. Keep feeds disabled until you have checked their terms and location fields.
- Edit `config/profile.yaml` and add only verified candidate facts.
- Use `prompts/application_brief.md` with a current CV and a specific vacancy for assisted tailoring.

Many job portals do not provide public feeds. Use manual CSV import where necessary. The scout does not bypass logins, CAPTCHAs, paywalls or anti-bot controls. It does not submit applications, send emails, or guarantee that vacancies are still open. Verify every vacancy on the employer's own careers page.

The Python workflow stores records locally in SQLite under `data/`; generated reports are written under `output/`. The browser app stores records in browser local storage. Never commit a CV, credentials, database or personal contact details to a public repository.
