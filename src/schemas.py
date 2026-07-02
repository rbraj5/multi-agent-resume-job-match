from __future__ import annotations

from typing import TypedDict

from pydantic import BaseModel, Field


class ResumeAnalysis(BaseModel):
    detected_terms: list[str]
    evidence_bullets: list[str]


class JobAnalysis(BaseModel):
    required_terms: list[str]
    summary: str


class MatchScore(BaseModel):
    score: int
    matched_terms: list[str]
    missing_terms: list[str]


class ResumeGuidance(BaseModel):
    guidance: list[str] = Field(default_factory=list)
    report: str


class ResumeMatchState(TypedDict, total=False):
    resume_text: str
    job_text: str
    resume_analysis: ResumeAnalysis
    job_analysis: JobAnalysis
    match_score: MatchScore
    guidance: ResumeGuidance
    execution_mode: str
    completed_nodes: list[str]
    warnings: list[str]
