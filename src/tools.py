from __future__ import annotations

import re

from src.schemas import JobAnalysis, MatchScore, ResumeAnalysis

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


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def extract_terms(text: str) -> set[str]:
    normalized = normalize(text)
    terms = {skill for skill in KNOWN_SKILLS if skill in normalized}
    words = re.findall(r"[a-zA-Z][a-zA-Z+#.-]{2,}", normalized)
    terms.update(word for word in words if word not in STOPWORDS and len(word) > 3)
    return terms


def parse_resume(resume_text: str) -> ResumeAnalysis:
    bullets = [line.strip("- ").strip() for line in resume_text.splitlines() if line.strip().startswith("-")]
    return ResumeAnalysis(
        detected_terms=sorted(extract_terms(resume_text)),
        evidence_bullets=bullets[:3],
    )


def extract_job_requirements(job_text: str) -> JobAnalysis:
    return JobAnalysis(
        required_terms=sorted(extract_terms(job_text)),
        summary="The role appears to value technical skills, practical project delivery, and clear communication.",
    )


def score_match(resume_terms: list[str], job_terms: list[str]) -> MatchScore:
    resume_set = set(resume_terms)
    job_set = set(job_terms)
    matched = sorted(resume_set & job_set)
    missing = sorted(job_set - resume_set)
    score = round((len(matched) / max(len(job_set), 1)) * 100)
    return MatchScore(score=score, matched_terms=matched, missing_terms=missing)
