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

- Search live public feeds from **Remotive** (remote roles) and **Arbeitnow** (Europe-focused roles) using a keyword query.
- Filter by available market, posting age and search depth; rank matches and remove duplicate listings.
- Open the original vacancy and save suitable roles directly into the application tracker.
- India searches also generate direct search links for LinkedIn, Naukri, Indeed India and Foundit.

**Coverage limitations:** the public feeds are not a complete index of all jobs. Arbeitnow is Europe-focused and Remotive is remote-first; the browser edition does not currently have a comprehensive India or UK job-board API. India results therefore rely on external search links. Search runs when you press the search button; it is not a background alert service. Data is stored in that browser's local storage and does not automatically sync between devices. Export a JSON backup regularly. Match ranking is a keyword heuristic, not a hiring or visa eligibility score.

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
