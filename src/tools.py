from __future__ import annotations

import re

from src.schemas import JobAnalysis, MatchReview, MatchScore, ResumeAnalysis

STOPWORDS = {
    "and", "or", "the", "a", "an", "to", "of", "for", "with", "in", "on", "we",
    "are", "is", "be", "should", "using", "candidate", "experience", "looking",
}

KNOWN_SKILLS = {
    "python", "sql", "pandas", "numpy", "scikit-learn", "sklearn", "ml", "streamlit",
    "excel", "git", "docker", "cloud", "rest", "api", "apis", "testing",
    "unit testing", "machine learning", "supervised learning", "feature engineering",
    "model evaluation", "data visualization", "dashboard", "dashboarding",
    "preprocessing", "classification", "regression",
}

SYNONYMS = {
    "apis": "api",
    "dashboard": "dashboarding",
    "dashboards": "dashboarding",
    "ml": "machine learning",
    "sklearn": "scikit-learn",
}

PRIORITY_TERMS = {
    "python",
    "sql",
    "pandas",
    "scikit-learn",
    "git",
    "model evaluation",
    "feature engineering",
    "dashboarding",
    "machine learning",
    "supervised learning",
}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def canonicalize(term: str) -> str:
    return SYNONYMS.get(term.strip().lower(), term.strip().lower())


def extract_terms(text: str) -> set[str]:
    normalized = normalize(text)
    terms = {skill for skill in KNOWN_SKILLS if skill in normalized}
    words = re.findall(r"[a-zA-Z][a-zA-Z+#.-]{2,}", normalized)
    terms.update(word for word in words if word not in STOPWORDS and len(word) > 3)
    return {canonicalize(term) for term in terms}


def parse_resume(resume_text: str) -> ResumeAnalysis:
    bullets = [line.strip("- ").strip() for line in resume_text.splitlines() if line.strip().startswith("-")]
    return ResumeAnalysis(
        detected_terms=sorted(extract_terms(resume_text)),
        evidence_bullets=bullets[:3],
        bullet_count=len(bullets),
    )


def extract_job_requirements(job_text: str) -> JobAnalysis:
    required_terms = sorted(extract_terms(job_text))
    return JobAnalysis(
        required_terms=required_terms,
        priority_terms=sorted(set(required_terms) & PRIORITY_TERMS),
        summary="The role appears to value technical skills, practical project delivery, and clear communication.",
    )


def score_match(resume_terms: list[str], job_terms: list[str]) -> MatchScore:
    resume_set = set(resume_terms)
    job_set = set(job_terms)
    matched = sorted(resume_set & job_set)
    missing = sorted(job_set - resume_set)
    coverage_ratio = len(matched) / max(len(job_set), 1)
    score = round(coverage_ratio * 100)
    return MatchScore(
        score=score,
        matched_terms=matched,
        missing_terms=missing,
        coverage_ratio=round(coverage_ratio, 3),
    )


def review_match(resume: ResumeAnalysis, job: JobAnalysis, match: MatchScore) -> MatchReview:
    critical_missing = sorted(set(match.missing_terms) & PRIORITY_TERMS)
    risk_flags: list[str] = []
    actions: list[str] = []

    if resume.bullet_count == 0:
        risk_flags.append("Resume has no bullet-level evidence to validate claims.")
        actions.append("Add concise evidence bullets before using this for a role-specific review.")
    if critical_missing:
        risk_flags.append(f"Missing priority requirements: {', '.join(critical_missing[:6])}.")
        actions.append("Add truthful evidence for priority requirements or leave the gap visible.")
    if not job.required_terms:
        risk_flags.append("No job requirements were extracted from the target description.")
        actions.append("Review the job description input quality before interpreting the score.")

    if match.score >= 70 and not risk_flags:
        status = "Strong alignment"
        requires_review = False
        rationale = "The resume covers the main extracted requirements with enough evidence for direct guidance."
        actions.append("Prioritize stronger impact metrics and role-specific ordering.")
    elif match.score >= 50:
        status = "Moderate alignment with evidence gaps"
        requires_review = True
        rationale = "The resume has relevant overlap, but important requirements still need explicit evidence."
    else:
        status = "Low alignment requiring targeted evidence review"
        requires_review = True
        rationale = "The resume misses too many extracted role requirements for direct optimization."

    actions.append("Do not invent experience; only rewrite or emphasize work that can be supported.")
    return MatchReview(
        status=status,
        requires_evidence_review=requires_review,
        rationale=rationale,
        risk_flags=risk_flags,
        recommended_actions=actions,
    )
