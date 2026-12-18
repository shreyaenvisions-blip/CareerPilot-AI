"""Stable Streamlit front end for CareerPilot AI."""
from __future__ import annotations
import uuid
from pathlib import Path
import streamlit as st
from pypdf import PdfReader

from src.agent.graph import run_analysis
from src.agent.tools import save_prep_sheet
from src.config import PROJECT_ROOT, make_langfuse_handler

st.set_page_config(page_title="CareerPilot AI", page_icon="🎯", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1200px;}
.hero {padding: 1.35rem 1.55rem; border-radius: 18px; background: linear-gradient(115deg,#102b46,#155e75); color: white; margin-bottom: 1.2rem;}
.hero h1 {color:white; margin:0 0 .35rem 0; font-size:2.1rem;}
.hero p {color:#d9edf5; margin:0; font-size:1rem;}
.small-note {color:#64748b; font-size:.88rem;}
div[data-testid="stMetric"] {background:#f4f8fb; border:1px solid #e2e8f0; padding:14px; border-radius:12px;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>🎯 CareerPilot AI</h1><p>Resume vs Job Description · Skill Gap Analysis · Interview Preparation</p></div>', unsafe_allow_html=True)
st.caption("A transparent, supportive career-readiness assistant. Your match score reflects listed skill coverage—not your probability of getting hired.")

with st.sidebar:
    st.header("CareerPilot workspace")
    st.markdown("**Workflow**")
    st.write("1. Add your resume")
    st.write("2. Add a target job description")
    st.write("3. Analyse skill alignment")
    st.write("4. Review interview preparation")
    st.divider()
    st.caption("Core analysis runs locally. Ollama and Langfuse are optional integrations.")


def extract_upload(upload):
    if upload is None:
        return ""
    if upload.name.lower().endswith(".pdf"):
        try:
            reader = PdfReader(upload)
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            st.error(f"Could not read the PDF: {exc}")
            return ""
    return upload.getvalue().decode("utf-8", errors="replace")

sample_resume = (PROJECT_ROOT / "data" / "sample_resume.txt").read_text(encoding="utf-8")
sample_jd = (PROJECT_ROOT / "data" / "sample_job_description.txt").read_text(encoding="utf-8")

profile_tab, report_tab, about_tab = st.tabs(["📝 Resume & Job Description", "📊 Analysis report", "ℹ️ About the agent"])
with profile_tab:
    st.subheader("Build your analysis")
    st.info("You can upload a PDF/TXT file or paste text directly. Use the sample data to test the workflow immediately.")
    if st.button("Load sample resume and job description", key="load_sample"):
        st.session_state["resume_editor"] = sample_resume
        st.session_state["jd_editor"] = sample_jd
    c1,c2=st.columns(2)
    with c1:
        st.markdown("#### 1 · Candidate resume")
        resume_upload=st.file_uploader("Upload resume (PDF or TXT)",type=["pdf","txt"],key="resume_upload")
        uploaded_resume=extract_upload(resume_upload)
        resume_default=uploaded_resume or st.session_state.get("resume_text","")
        resume_text=st.text_area("Paste or edit resume text",value=resume_default,height=280,key="resume_editor")
    with c2:
        st.markdown("#### 2 · Target job description")
        jd_upload=st.file_uploader("Upload job description (PDF or TXT)",type=["pdf","txt"],key="jd_upload")
        uploaded_jd=extract_upload(jd_upload)
        jd_default=uploaded_jd or st.session_state.get("jd_text","")
        jd_text=st.text_area("Paste or edit job description",value=jd_default,height=280,key="jd_editor")
    role=st.text_input("Target role",placeholder="e.g. Junior Data Analyst",key="target_role")
    use_ollama=st.checkbox("Use local Ollama qwen3:4b for AI-generated interview questions (optional)",value=False)
    if use_ollama:
        st.caption("Ollama must be installed, running, and have qwen3:4b downloaded. If unavailable, the app falls back to local questions.")
    run=st.button("🚀 Analyse resume and generate prep plan",type="primary",use_container_width=True)
    if run:
        if not resume_text.strip() or not jd_text.strip():
            st.error("Please provide both resume text and job description.")
        else:
            session_id=str(uuid.uuid4())
            handler,langfuse_note=make_langfuse_handler(session_id)
            try:
                with st.spinner("CareerPilot is running the 3-stage analysis..."):
                    result=run_analysis(resume_text,jd_text,role,use_ollama,
                                        callbacks=[handler] if handler else None,session_id=session_id)
                st.session_state["careerpilot_report"]=result["report"]
                st.session_state["careerpilot_session"]=session_id
                st.session_state["careerpilot_langfuse_note"]=langfuse_note
                st.success("Analysis completed successfully. Open the Analysis report tab to review your results.")
                if langfuse_note:
                    st.caption(langfuse_note)
            except Exception as exc:
                st.error("The analysis could not be completed. The detailed error is shown below for troubleshooting.")
                st.exception(exc)

with report_tab:
    report=st.session_state.get("careerpilot_report")
    if not report:
        st.info("Your report will appear here after you run an analysis. Return to the first tab and load the sample data to try it.")
    else:
        st.subheader("Your skill alignment")
        m1,m2,m3=st.columns(3)
        m1.metric("Skill coverage",f'{report.get("match_score",0):g}%')
        m2.metric("Matched skills",len(report.get("matched_skills",[])))
        m3.metric("Skills to develop",len(report.get("missing_skills",[])))
        st.progress(max(0,min(100,int(report.get("match_score",0)))))
        left,right=st.columns(2)
        with left:
            st.markdown("#### Skills already aligned")
            for skill in report.get("matched_skills",[]): st.markdown(f"- ✅ {skill.title()}")
            if not report.get("matched_skills"): st.write("No direct matches identified from the current skill vocabulary.")
            st.markdown("#### Additional resume skills")
            st.write(", ".join(report.get("extra_skills",[])) or "None identified")
        with right:
            st.markdown("#### Recommended development areas")
            for skill in report.get("missing_skills",[]): st.markdown(f"- 📌 {skill.title()}")
            if not report.get("missing_skills"): st.write("No gaps identified in the supported skill vocabulary.")
        st.divider()
        st.subheader("Interview preparation")
        for i,q in enumerate(report.get("questions",[]),1):
            st.markdown(f"**Q{i}.** {q}")
        st.divider()
        sheet=save_prep_sheet(report,str(PROJECT_ROOT/"careerpilot_prep_sheet.md"))
        st.download_button("⬇️ Download interview preparation sheet",data=Path(sheet).read_bytes(),
                           file_name="careerpilot_prep_sheet.md",mime="text/markdown")
        with st.expander("View structured agent output"):
            st.json(report)
        st.caption(f"Session ID: {st.session_state.get('careerpilot_session','local-session')}")
        note=st.session_state.get("careerpilot_langfuse_note")
        if note: st.caption(note)

with about_tab:
    st.subheader("How CareerPilot works")
    st.markdown("""
    CareerPilot AI uses a **sequential three-stage LangGraph workflow**:
    1. **Extract skills** — identifies skills using a transparent, curated alias dictionary.
    2. **Score the gap** — calculates exact skill overlap and lists missing/additional skills.
    3. **Prepare for interviews** — generates role-relevant questions, optionally using local Ollama.

    **Observability:** A Langfuse callback is attached when valid credentials are configured. The analysis remains usable without Langfuse.

    **Responsible use:** This is a career preparation aid, not a hiring decision tool. Review the extracted skills and generated questions before relying on them.
    """)
