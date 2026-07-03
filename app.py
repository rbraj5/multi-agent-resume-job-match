from __future__ import annotations

from pathlib import Path

import streamlit as st

from src.graph import run_resume_match_workflow

SAMPLE_RESUME = Path("sample_data/resume.txt")
SAMPLE_JOB = Path("sample_data/job_description.txt")


def read_upload(uploaded_file, fallback: Path) -> str:
    if uploaded_file is None:
        return fallback.read_text(encoding="utf-8")
    return uploaded_file.read().decode("utf-8", errors="replace")


def main() -> None:
    st.set_page_config(page_title="Multi-Agent Resume Job-Match Bot", layout="wide")
    st.title("Multi-Agent Resume Job-Match Bot")

    left, right = st.columns(2)
    with left:
        resume_file = st.file_uploader("Upload resume text file", type=["txt"])
        resume_text = st.text_area("Resume text", read_upload(resume_file, SAMPLE_RESUME), height=300)
    with right:
        job_file = st.file_uploader("Upload job description text file", type=["txt"])
        job_text = st.text_area("Job description", read_upload(job_file, SAMPLE_JOB), height=300)

    state = run_resume_match_workflow(resume_text, job_text)
    st.caption(f"Execution mode: {state['execution_mode']}")
    st.write("Completed graph nodes:", " -> ".join(state["completed_nodes"]))

    if state.get("warnings"):
        for warning in state["warnings"]:
            st.warning(warning)

    st.metric("Match Score", f"{state['match_score'].score}%")
    with st.expander("Resume Parser", expanded=True):
        st.json(state["resume_analysis"].model_dump())
    with st.expander("Job Requirement Extractor", expanded=True):
        st.json(state["job_analysis"].model_dump())
    with st.expander("Match Scorer", expanded=True):
        st.json(state["match_score"].model_dump())
    with st.expander("Match Review", expanded=True):
        st.json(state["match_review"].model_dump())
    with st.expander("Graph Trace", expanded=False):
        for event in state["trace_events"]:
            st.write(f"**{event.node}:** {event.summary}")
    with st.expander("Improvement Coach", expanded=True):
        st.markdown(state["guidance"].report)


if __name__ == "__main__":
    main()
