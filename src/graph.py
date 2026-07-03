from __future__ import annotations

import os

from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph

from src.schemas import ResumeGuidance, ResumeMatchState, TraceEvent
from src.tools import extract_job_requirements, parse_resume, review_match, score_match


def _completed(state: ResumeMatchState, node: str) -> list[str]:
    return [*state.get("completed_nodes", []), node]


def _trace(state: ResumeMatchState, node: str, summary: str) -> list[TraceEvent]:
    return [*state.get("trace_events", []), TraceEvent(node=node, summary=summary)]


def _parse_resume_node(state: ResumeMatchState) -> ResumeMatchState:
    resume_analysis = parse_resume(state["resume_text"])
    return {
        "resume_analysis": resume_analysis,
        "completed_nodes": _completed(state, "parse_resume"),
        "trace_events": _trace(
            state,
            "parse_resume",
            f"Detected {len(resume_analysis.detected_terms)} resume terms and {resume_analysis.bullet_count} evidence bullets.",
        ),
    }


def _extract_job_node(state: ResumeMatchState) -> ResumeMatchState:
    job_analysis = extract_job_requirements(state["job_text"])
    return {
        "job_analysis": job_analysis,
        "completed_nodes": _completed(state, "extract_job_requirements"),
        "trace_events": _trace(
            state,
            "extract_job_requirements",
            f"Extracted {len(job_analysis.required_terms)} requirements including {len(job_analysis.priority_terms)} priority terms.",
        ),
    }


def _score_match_node(state: ResumeMatchState) -> ResumeMatchState:
    match_score = score_match(
        state["resume_analysis"].detected_terms,
        state["job_analysis"].required_terms,
    )
    return {
        "match_score": match_score,
        "completed_nodes": _completed(state, "score_match"),
        "trace_events": _trace(
            state,
            "score_match",
            f"Calculated {match_score.score}% coverage with {len(match_score.missing_terms)} missing terms.",
        ),
    }


def _review_match_node(state: ResumeMatchState) -> ResumeMatchState:
    review = review_match(state["resume_analysis"], state["job_analysis"], state["match_score"])
    return {
        "match_review": review,
        "completed_nodes": _completed(state, "review_match"),
        "trace_events": _trace(state, "review_match", review.rationale),
    }


def _route_after_review(state: ResumeMatchState) -> str:
    return "evidence_review" if state["match_review"].requires_evidence_review else "generate_resume_guidance"


def _evidence_review_node(state: ResumeMatchState) -> ResumeMatchState:
    return {
        "completed_nodes": _completed(state, "evidence_review"),
        "trace_events": _trace(
            state,
            "evidence_review",
            "Evidence gaps were routed through a safety review before generating guidance.",
        ),
    }


def _deterministic_guidance(state: ResumeMatchState) -> ResumeGuidance:
    match = state["match_score"]
    resume = state["resume_analysis"]
    job = state["job_analysis"]
    review = state["match_review"]
    guidance: list[str] = []

    if match.matched_terms:
        guidance.append("Keep matched strengths visible near the top of the resume.")
        guidance.extend(f"Matched strength: {term}" for term in match.matched_terms[:4])

    if match.missing_terms:
        guidance.append("Add evidence for missing requirements only where truthful and supportable.")
        guidance.extend(f"Gap to evidence: {term}" for term in match.missing_terms[:6])
        guidance.append("Rewrite bullets with concrete action, tool, and outcome language.")
    else:
        guidance.append("The resume covers the main requirements; improve impact with metrics and outcomes.")

    guidance.extend(review.recommended_actions[:4])

    report_lines = [
        "# Resume Job-Match Report",
        "",
        f"## Match Score\n{match.score}%",
        "",
        "## Match Review",
        f"- Status: {review.status}",
        f"- Evidence review required: {'yes' if review.requires_evidence_review else 'no'}",
        f"- Rationale: {review.rationale}",
        f"- Risk flags: {'; '.join(review.risk_flags) or 'none'}",
        "",
        "## Resume Evidence",
        f"- Detected terms: {', '.join(resume.detected_terms) or 'none'}",
        f"- Evidence bullets reviewed: {resume.bullet_count}",
        "",
        "## Job Requirements",
        f"- Required terms: {', '.join(job.required_terms) or 'none'}",
        f"- Priority terms: {', '.join(job.priority_terms) or 'none'}",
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
            f"Match review: {state['match_review'].model_dump()}\n"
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
        "trace_events": _trace(
            state,
            "generate_resume_guidance",
            f"Generated {execution_mode.lower()} report.",
        ),
    }


def build_graph():
    graph = StateGraph(ResumeMatchState)
    graph.add_node("parse_resume", _parse_resume_node)
    graph.add_node("extract_job_requirements", _extract_job_node)
    graph.add_node("score_match", _score_match_node)
    graph.add_node("review_match", _review_match_node)
    graph.add_node("evidence_review", _evidence_review_node)
    graph.add_node("generate_resume_guidance", _guidance_node)
    graph.add_edge(START, "parse_resume")
    graph.add_edge("parse_resume", "extract_job_requirements")
    graph.add_edge("extract_job_requirements", "score_match")
    graph.add_edge("score_match", "review_match")
    graph.add_conditional_edges(
        "review_match",
        _route_after_review,
        {
            "evidence_review": "evidence_review",
            "generate_resume_guidance": "generate_resume_guidance",
        },
    )
    graph.add_edge("evidence_review", "generate_resume_guidance")
    graph.add_edge("generate_resume_guidance", END)
    return graph.compile()


def run_resume_match_workflow(resume_text: str, job_text: str) -> ResumeMatchState:
    return build_graph().invoke(
        {
            "resume_text": resume_text,
            "job_text": job_text,
            "completed_nodes": [],
            "trace_events": [],
            "warnings": [],
            "execution_mode": "Deterministic fallback",
        }
    )
