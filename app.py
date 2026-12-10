import io
import sqlite3
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

from jobpilot_india.core import (
    DB, OUT, add_note, connect, import_csv, report, scout, update_status
)
from jobpilot_india.application_workspace import (
    analyse_application, build_cover_letter_framework, interview_questions
)

st.set_page_config(
    page_title="JobPilot India",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.block-container {padding-top: 2rem; padding-bottom: 3rem;}
[data-testid="stMetric"] {background: #f6f8fb; border: 1px solid #e6eaf0; padding: 14px 16px; border-radius: 12px;}
.jobpilot-muted {color: #667085; font-size: .9rem;}
</style>
""", unsafe_allow_html=True)


def load_jobs():
    if not DB.exists():
        return pd.DataFrame()
    con = connect()
    try:
        return pd.read_sql_query(
            "SELECT id, title, company, location, url, posted_at, family, score, reasons, status, notes, source "
            "FROM jobs ORDER BY score DESC, posted_at DESC, id DESC",
            con,
        )
    finally:
        con.close()


def show_action_result(message):
    if message:
        st.toast(message)


st.title("🎯 JobPilot India")
st.caption("Your India-focused job search and application command centre.")

with st.sidebar:
    st.header("Workspace")
    page = st.radio("Navigate", ["Dashboard", "Find & import jobs", "Application tracker", "Application workspace", "Reports"])
    st.divider()
    st.subheader("Quick actions")
    if st.button("↻ Run job scout", use_container_width=True, help="Checks the RSS/Atom feeds enabled in config/settings.yaml"):
        with st.spinner("Checking enabled feeds…"):
            result = scout()
        st.success(result)
        st.rerun()
    if st.button("Generate reports", use_container_width=True):
        st.success(report())
    st.caption("Jobs and application notes are stored locally on this computer.")

jobs = load_jobs()
if jobs.empty:
    jobs = pd.DataFrame(columns=[
        "id", "title", "company", "location", "url", "posted_at",
        "family", "score", "reasons", "status", "notes", "source"
    ])

total = len(jobs)
new_count = int((jobs["status"] == "new").sum()) if total else 0
applied_count = int(jobs["status"].isin(["applied", "interview"]).sum()) if total else 0
interview_count = int((jobs["status"] == "interview").sum()) if total else 0

if page == "Dashboard":
    st.subheader("Your job search at a glance")
    a, b, c, d = st.columns(4)
    a.metric("Jobs saved", total)
    b.metric("New to review", new_count)
    c.metric("Applications active", applied_count)
    d.metric("Interviews", interview_count)

    left, right = st.columns([1.7, 1])
    with left:
        st.markdown("#### Best matches")
        if total:
            top = jobs.head(8).copy()
            top["match"] = top["score"].map(lambda x: f"{float(x):.0f}/100")
            st.dataframe(
                top[["title", "company", "location", "family", "match", "status"]],
                hide_index=True, use_container_width=True,
            )
        else:
            st.info("Your shortlist is empty. Import a vacancy or run the scout after enabling a permitted feed.")
    with right:
        st.markdown("#### Application pipeline")
        if total:
            counts = jobs["status"].value_counts().rename_axis("status").reset_index(name="jobs")
            st.bar_chart(counts.set_index("status"))
        else:
            st.write("Your application stages will appear here as you start tracking roles.")
    st.markdown("#### How to get started")
    st.markdown(
        "1. Add vacancies using **Find & import jobs** or enable a permitted RSS/Atom feed.\n"
        "2. Review the match score and open the employer's vacancy page.\n"
        "3. Move promising roles to **Interested**, then **Applied** and **Interview** as you progress.\n"
        "4. Keep notes and export your ranked shortlist from **Reports**."
    )

elif page == "Find & import jobs":
    st.subheader("Find and add vacancies")
    st.write("Import a CSV of roles you have found, or run the configured feed scout.")
    uploaded = st.file_uploader("Upload vacancies CSV", type=["csv"], help="Expected columns: title, company, location, url, description, posted_at, source")
    if uploaded is not None:
        st.download_button(
            "Download CSV template",
            data="title,company,location,url,description,posted_at,source\n",
            file_name="jobpilot_jobs_template.csv",
            mime="text/csv",
        )
        if st.button("Import this CSV", type="primary"):
            try:
                with tempfile.NamedTemporaryFile(mode="wb", suffix=".csv", delete=False) as tmp:
                    tmp.write(uploaded.getvalue())
                    temp_path = tmp.name
                result = import_csv(temp_path)
                Path(temp_path).unlink(missing_ok=True)
                st.success(result)
                st.rerun()
            except Exception as exc:
                st.error(f"Could not import CSV: {exc}")
    st.divider()
    st.markdown("#### Enabled feed sources")
    st.caption("Edit config/settings.yaml and set enabled: true for feeds that allow automated access. JobPilot does not bypass logins, CAPTCHAs or anti-bot controls.")
    if total:
        st.markdown("#### Existing saved vacancies")
        st.dataframe(jobs[["title", "company", "location", "score", "status"]], hide_index=True, use_container_width=True)

elif page == "Application tracker":
    st.subheader("Application tracker")
    if total == 0:
        st.info("Import some vacancies first. They will appear here for tracking.")
    else:
        statuses = ["new", "interested", "applied", "interview", "rejected", "offer", "closed", "skipped"]
        selected_id = st.selectbox(
            "Choose a vacancy",
            jobs["id"].astype(int).tolist(),
            format_func=lambda job_id: (
                f"#{job_id} · "
                f"{jobs.loc[jobs['id'] == job_id, 'title'].iloc[0]} — "
                f"{jobs.loc[jobs['id'] == job_id, 'company'].iloc[0]}"
            ),
        )
        selected = jobs.loc[jobs["id"] == selected_id].iloc[0]
        st.markdown(f"### {selected['title']}")
        st.write(f"**{selected['company']}** · {selected['location']}")
        st.write(f"Match score: **{float(selected['score']):.0f}/100** · Role family: **{selected['family']}**")
        if selected["url"]:
            st.link_button("Open vacancy / employer page", selected["url"])
        new_status = st.selectbox("Application status", statuses, index=statuses.index(selected["status"]) if selected["status"] in statuses else 0)
        note_text = st.text_area("Notes", value=selected["notes"] or "", placeholder="Recruiter name, application date, follow-up reminder…")
        if st.button("Save changes", type="primary"):
            status_result = update_status(int(selected_id), new_status)
            note_result = add_note(int(selected_id), note_text)
            st.success(f"{status_result} {note_result}")
            st.rerun()
        st.divider()
        st.markdown("#### All tracked roles")
        st.dataframe(jobs[["id", "title", "company", "status", "notes"]], hide_index=True, use_container_width=True)


elif page == "Application workspace":
    st.subheader("Tailor an application — using evidence, not guesswork")
    st.write("Paste one vacancy and the CV text you want to use. JobPilot compares the advert with the text you provide; it does not verify facts or invent missing experience.")
    with st.form("application_workspace_form"):
        role = st.text_input("Job title", placeholder="e.g. Junior Legal Associate")
        company = st.text_input("Employer", placeholder="e.g. Example Legal")
        job_description = st.text_area("Full job description", height=260, placeholder="Paste the vacancy description, including requirements and responsibilities…")
        cv_text = st.text_area("Your CV text", height=260, placeholder="Paste your current CV text. Avoid adding information you cannot verify…")
        submitted = st.form_submit_button("Analyse this application", type="primary")
    if submitted:
        if not job_description.strip() or not cv_text.strip():
            st.error("Please provide both the job description and your CV text.")
        else:
            result = analyse_application(job_description, cv_text)
            st.session_state["jp_application_result"] = result
            st.session_state["jp_application_role"] = role
            st.session_state["jp_application_company"] = company
    result = st.session_state.get("jp_application_result")
    if result:
        st.divider()
        st.markdown("#### Requirement-by-requirement evidence check")
        st.caption("Keyword overlap is a review aid, not an eligibility score. Read each requirement and confirm the context yourself.")
        if result["requirements"]:
            st.dataframe(pd.DataFrame(result["requirements"]), hide_index=True, use_container_width=True)
        else:
            st.info("No clearly worded requirements were detected. Review the advert manually; try including its essential criteria section.")
        st.markdown("#### CV evidence available")
        evidence = result["evidence_lines"]
        if evidence:
            for line in evidence:
                st.markdown(f"- {line}")
        else:
            st.info("No usable CV bullet lines were detected. You can still review the requirement matrix.")
        st.markdown("#### Cover-letter framework")
        letter = build_cover_letter_framework(
            st.session_state.get("jp_application_company", ""),
            st.session_state.get("jp_application_role", ""),
            evidence,
        )
        letter = st.text_area("Edit before using", value=letter, height=360, key="jp_cover_letter")
        st.download_button("Download cover-letter draft", letter, "jobpilot_cover_letter_draft.txt", "text/plain")
        st.markdown("#### Interview preparation")
        for i, question in enumerate(interview_questions(result["requirements"]), 1):
            st.markdown(f"{i}. {question}")
        st.download_button(
            "Download requirement analysis (CSV)",
            pd.DataFrame(result["requirements"]).to_csv(index=False).encode("utf-8-sig"),
            "jobpilot_requirement_analysis.csv",
            "text/csv",
        )
        st.warning("This workspace does not determine legal eligibility, verify vacancy status, or submit applications. Check every claim and requirement before sending anything.")

elif page == "Reports":
    st.subheader("Ranked shortlist and reports")
    st.write("Generate a fresh CSV and Markdown digest from your saved vacancies.")
    if st.button("Build reports", type="primary"):
        st.success(report())
    if total:
        export = jobs.copy()
        csv_bytes = export.to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇ Download ranked vacancies (CSV)", csv_bytes, "jobpilot_india_ranked_jobs.csv", "text/csv")
        st.dataframe(export[["score", "title", "company", "location", "family", "status", "url"]], hide_index=True, use_container_width=True)
    else:
        st.info("No saved vacancies yet. Import roles first.")

st.divider()
st.caption("JobPilot India v2.0 · Local-first · Verify every vacancy on the employer's website. No automatic applications are submitted.")
