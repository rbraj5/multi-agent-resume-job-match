from __future__ import annotations

import os

from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph

from src.schemas import ResumeGuidance, ResumeMatchState
from src.tools import extract_job_requirements, parse_resume, score_match


def _completed(state: ResumeMatchState, node: str) -> list[str]:
    return [*state.get("completed_nodes", []), node]


def _parse_resume_node(state: ResumeMatchState) -> ResumeMatchState:
    return {
        "resume_analysis": parse_resume(state["resume_text"]),
        "completed_nodes": _completed(state, "parse_resume"),
    }


def _extract_job_node(state: ResumeMatchState) -> ResumeMatchState:
    return {
        "job_analysis": extract_job_requirements(state["job_text"]),
        "completed_nodes": _completed(state, "extract_job_requirements"),
    }


def _score_match_node(state: ResumeMatchState) -> ResumeMatchState:
    return {
        "match_score": score_match(
            state["resume_analysis"].detected_terms,
            state["job_analysis"].required_terms,
        ),
        "completed_nodes": _completed(state, "score_match"),
    }


def _deterministic_guidance(state: ResumeMatchState) -> ResumeGuidance:
    match = state["match_score"]
    resume = state["resume_analysis"]
    job = state["job_analysis"]
    guidance: list[str] = []

    if match.matched_terms:
        guidance.append("Keep matched strengths visible near the top of the resume.")
        guidance.extend(f"Matched strength: {term}" for term in match.matched_terms[:4])

    if match.missing_terms:
        guidance.append("Add evidence for missing requirements only where truthful.")
        guidance.extend(f"Gap to evidence: {term}" for term in match.missing_terms[:6])
        guidance.append("Rewrite bullets with concrete action, tool, and outcome language.")
    else:
        guidance.append("The resume covers the main requirements; improve impact with metrics and outcomes.")

    report_lines = [
        "# Resume Job-Match Report",
        "",
        f"## Match Score\n{match.score}%",
        "",
        "## Resume Evidence",
        f"- Detected terms: {', '.join(resume.detected_terms) or 'none'}",
        f"- Evidence bullets reviewed: {len(resume.evidence_bullets)}",
        "",
        "## Job Requirements",
        f"- Required terms: {', '.join(job.required_terms) or 'none'}",
        f"- Summary: {job.summary}",
        "",
        "## Guidance",
        *[f"- {item}" for item in guidance],
    ]
    return ResumeGuidance(guidance=guidance, report="\n".join(report_lines))


def _llm_guidance(state: ResumeMatchState) -> tuple[ResumeGuidance, list[str]]:
    load_dotenv()
    if not os.getenv("OPENAI_API_KEY"):
        return _deterministic_guidance(state), []

    try:
        from langchain_openai import ChatOpenAI

        model = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0)
        response = model.invoke(
            "Create a concise resume-to-job match report for a reviewer. "
            "Use only the structured facts below. Do not invent candidate experience.\n\n"
            f"Resume analysis: {state['resume_analysis'].model_dump()}\n"
            f"Job analysis: {state['job_analysis'].model_dump()}\n"
            f"Match score: {state['match_score'].model_dump()}\n"
        )
        guidance = _deterministic_guidance(state)
        return ResumeGuidance(guidance=guidance.guidance, report=str(response.content)), []
    except Exception as exc:  # pragma: no cover
        return _deterministic_guidance(state), [f"LLM synthesis failed; deterministic guidance used. Reason: {exc}"]


def _guidance_node(state: ResumeMatchState) -> ResumeMatchState:
    guidance, warnings = _llm_guidance(state)
    execution_mode = "LLM-assisted synthesis" if os.getenv("OPENAI_API_KEY") and not warnings else "Deterministic fallback"
    return {
        "guidance": guidance,
        "warnings": [*state.get("warnings", []), *warnings],
        "execution_mode": execution_mode,
        "completed_nodes": _completed(state, "generate_resume_guidance"),
    }


def build_graph():
    graph = StateGraph(ResumeMatchState)
    graph.add_node("parse_resume", _parse_resume_node)
    graph.add_node("extract_job_requirements", _extract_job_node)
    graph.add_node("score_match", _score_match_node)
    graph.add_node("generate_resume_guidance", _guidance_node)
    graph.add_edge(START, "parse_resume")
    graph.add_edge("parse_resume", "extract_job_requirements")
    graph.add_edge("extract_job_requirements", "score_match")
    graph.add_edge("score_match", "generate_resume_guidance")
    graph.add_edge("generate_resume_guidance", END)
    return graph.compile()


def run_resume_match_workflow(resume_text: str, job_text: str) -> ResumeMatchState:
    return build_graph().invoke(
        {
            "resume_text": resume_text,
            "job_text": job_text,
            "completed_nodes": [],
            "warnings": [],
            "execution_mode": "Deterministic fallback",
        }
    )
