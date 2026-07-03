from __future__ import annotations

from typing import TypedDict

from pydantic import BaseModel, Field


class ResumeAnalysis(BaseModel):
    detected_terms: list[str]
    evidence_bullets: list[str]
    bullet_count: int = 0


class JobAnalysis(BaseModel):
    required_terms: list[str]
    priority_terms: list[str] = Field(default_factory=list)
    summary: str


class MatchScore(BaseModel):
    score: int
    matched_terms: list[str]
    missing_terms: list[str]
    coverage_ratio: float = 0.0


class MatchReview(BaseModel):
    status: str
    requires_evidence_review: bool
    rationale: str
    risk_flags: list[str] = Field(default_factory=list)
    recommended_actions: list[str] = Field(default_factory=list)


class TraceEvent(BaseModel):
    node: str
    summary: str


class ResumeGuidance(BaseModel):
    guidance: list[str] = Field(default_factory=list)
    report: str


class ResumeMatchState(TypedDict, total=False):
    resume_text: str
    job_text: str
    resume_analysis: ResumeAnalysis
    job_analysis: JobAnalysis
    match_score: MatchScore
    match_review: MatchReview
    guidance: ResumeGuidance
    trace_events: list[TraceEvent]
    execution_mode: str
    completed_nodes: list[str]
    warnings: list[str]
