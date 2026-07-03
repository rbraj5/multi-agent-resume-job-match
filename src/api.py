from __future__ import annotations

import logging
import os
from uuid import uuid4

from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.graph import run_resume_match_workflow

PROJECT_NAME = "Multi-Agent Resume Job-Match Bot"
WORKFLOW_NODES = [
    "parse_resume",
    "extract_job_requirements",
    "score_match",
    "review_match",
    "evidence_review",
    "generate_resume_guidance",
]

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger("resume_match_api")

app = FastAPI(
    title=PROJECT_NAME,
    version=os.getenv("APP_VERSION", "0.1.0"),
    description="Production-ready FastAPI wrapper for the LangGraph resume-to-job matching workflow.",
)


class HealthResponse(BaseModel):
    service: str
    version: str
    status: str
    environment: str


class MetadataResponse(BaseModel):
    service: str
    workflow_nodes: list[str]
    execution_modes: list[str]
    llm_configured: bool


class ResumeWorkflowRequest(BaseModel):
    resume_text: str = Field(..., min_length=1)
    job_text: str = Field(..., min_length=1)


class ResumeWorkflowResponse(BaseModel):
    request_id: str
    execution_mode: str
    completed_nodes: list[str]
    trace_events: list[dict]
    warnings: list[str]
    resume_analysis: dict
    job_analysis: dict
    match_score: dict
    match_review: dict
    guidance: dict


@app.get("/health", response_model=HealthResponse, summary="Container health check")
def health() -> HealthResponse:
    return HealthResponse(
        service=PROJECT_NAME,
        version=os.getenv("APP_VERSION", "0.1.0"),
        status="healthy",
        environment=os.getenv("APP_ENV", "local"),
    )


@app.get("/ready", response_model=HealthResponse, summary="Runtime readiness check")
def ready() -> HealthResponse:
    return HealthResponse(
        service=PROJECT_NAME,
        version=os.getenv("APP_VERSION", "0.1.0"),
        status="ready",
        environment=os.getenv("APP_ENV", "local"),
    )


@app.get("/metadata", response_model=MetadataResponse, summary="Workflow metadata")
def metadata() -> MetadataResponse:
    return MetadataResponse(
        service=PROJECT_NAME,
        workflow_nodes=WORKFLOW_NODES,
        execution_modes=["Deterministic fallback", "LLM-assisted synthesis"],
        llm_configured=bool(os.getenv("OPENAI_API_KEY")),
    )


@app.post("/workflow", response_model=ResumeWorkflowResponse, summary="Run the LangGraph resume match workflow")
def workflow(payload: ResumeWorkflowRequest) -> ResumeWorkflowResponse:
    request_id = str(uuid4())
    logger.info("running resume match workflow request_id=%s", request_id)
    state = run_resume_match_workflow(payload.resume_text, payload.job_text)
    return ResumeWorkflowResponse(
        request_id=request_id,
        execution_mode=state["execution_mode"],
        completed_nodes=state["completed_nodes"],
        trace_events=[event.model_dump() for event in state.get("trace_events", [])],
        warnings=state.get("warnings", []),
        resume_analysis=state["resume_analysis"].model_dump(),
        job_analysis=state["job_analysis"].model_dump(),
        match_score=state["match_score"].model_dump(),
        match_review=state["match_review"].model_dump(),
        guidance=state["guidance"].model_dump(),
    )
