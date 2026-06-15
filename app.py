from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import streamlit as st


SAMPLE_RESUME = Path("sample_data/resume.txt")
SAMPLE_JOB = Path("sample_data/job_description.txt")

STOPWORDS = {
    "and", "or", "the", "a", "an", "to", "of", "for", "with", "in", "on", "we",
    "are", "is", "be", "should", "using", "candidate", "experience", "looking",
}

KNOWN_SKILLS = {
    "python", "sql", "pandas", "numpy", "scikit-learn", "sklearn", "streamlit",
    "excel", "git", "docker", "cloud", "rest", "api", "apis", "testing",
    "unit testing", "machine learning", "supervised learning", "feature engineering",
    "model evaluation", "data visualization", "dashboard", "dashboarding",
    "preprocessing", "classification", "regression",
}


@dataclass
class AgentResult:
    name: str
    output: str


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def extract_terms(text: str) -> set[str]:
    normalized = normalize(text)
    terms = {skill for skill in KNOWN_SKILLS if skill in normalized}
    words = re.findall(r"[a-zA-Z][a-zA-Z+#.-]{2,}", normalized)
    terms.update(word for word in words if word not in STOPWORDS and len(word) > 3)
    return terms


def resume_parser(resume_text: str) -> tuple[AgentResult, set[str]]:
    skills = extract_terms(resume_text)
    bullets = [line.strip("- ").strip() for line in resume_text.splitlines() if line.strip().startswith("-")]
    output = [
        f"Detected skills/keywords: {', '.join(sorted(skills)) or 'none'}",
        f"Experience bullets found: {len(bullets)}",
    ]
    if bullets:
        output.append("Strongest resume evidence:")
        output.extend(f"- {bullet}" for bullet in bullets[:3])
    return AgentResult("Resume Parser", "\n".join(output)), skills


def job_requirement_extractor(job_text: str) -> tuple[AgentResult, set[str]]:
    requirements = extract_terms(job_text)
    output = [
        f"Detected job requirements: {', '.join(sorted(requirements)) or 'none'}",
        "The role appears to value technical skills, practical project delivery, and clear communication.",
    ]
    return AgentResult("Job Requirement Extractor", "\n".join(output)), requirements


def match_scorer(resume_terms: set[str], job_terms: set[str]) -> tuple[AgentResult, dict[str, object]]:
    matched = sorted(resume_terms & job_terms)
    missing = sorted(job_terms - resume_terms)
    score = round((len(matched) / max(len(job_terms), 1)) * 100)
    summary = {
        "score": score,
        "matched": matched,
        "missing": missing,
    }
    output = [
        f"Match score: {score}%",
        f"Matched keywords: {', '.join(matched) or 'none'}",
        f"Missing keywords: {', '.join(missing[:12]) or 'none'}",
    ]
    return AgentResult("Match Scorer", "\n".join(output)), summary


def improvement_coach(summary: dict[str, object]) -> AgentResult:
    missing = list(summary["missing"])[:6]
    matched = list(summary["matched"])[:4]
    lines = []
    if matched:
        lines.append("Keep these strengths visible near the top of the resume:")
        lines.extend(f"- {item}" for item in matched)
    if missing:
        lines.append("Add evidence for these gaps only if truthful:")
        lines.extend(f"- {item}" for item in missing)
        lines.append("Suggested bullet rewrites:")
        for item in missing[:3]:
            lines.append(f"- Added hands-on exposure to {item} through a small project or coursework example.")
    else:
        lines.append("The resume already covers the main requirements. Improve impact by adding metrics and outcomes.")
    return AgentResult("Improvement Coach", "\n".join(lines))


def read_upload(uploaded_file, fallback: Path) -> str:
    if uploaded_file is None:
        return fallback.read_text(encoding="utf-8")
    return uploaded_file.read().decode("utf-8", errors="replace")


def main() -> None:
    st.set_page_config(page_title="Multi-Agent Resume Job-Match Bot", page_icon="🧾", layout="wide")
    st.title("Multi-Agent Resume Job-Match Bot")

    left, right = st.columns(2)
    with left:
        resume_file = st.file_uploader("Upload resume text file", type=["txt"])
        resume_text = st.text_area("Resume text", read_upload(resume_file, SAMPLE_RESUME), height=300)
    with right:
        job_file = st.file_uploader("Upload job description text file", type=["txt"])
        job_text = st.text_area("Job description", read_upload(job_file, SAMPLE_JOB), height=300)

    resume_result, resume_terms = resume_parser(resume_text)
    job_result, job_terms = job_requirement_extractor(job_text)
    score_result, score_summary = match_scorer(resume_terms, job_terms)
    coach_result = improvement_coach(score_summary)

    st.metric("Match Score", f"{score_summary['score']}%")
    for result in [resume_result, job_result, score_result, coach_result]:
        with st.expander(result.name, expanded=True):
            st.markdown(result.output)


if __name__ == "__main__":
    main()
