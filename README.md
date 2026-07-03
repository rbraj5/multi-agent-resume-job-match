# Multi-Agent Resume Job-Match Bot

Multi-Agent Resume Job-Match Bot is a Streamlit application for comparing resume content against a target job description. The application uses LangGraph to orchestrate resume parsing, job requirement extraction, match scoring, and improvement guidance, with optional LangChain/OpenAI synthesis for the final report.

## Operational Context

The system supports candidate screening, career-support workflows, and internal review of resume alignment against role requirements. Keyword extraction and scoring are deterministic so the match result remains explainable and repeatable.

## LangGraph Workflow

```text
parse_resume -> extract_job_requirements -> score_match -> review_match
review_match -> evidence_review? -> generate_resume_guidance
```

- **parse_resume:** extracts skills, keywords, and supporting evidence from resume text.
- **extract_job_requirements:** identifies role requirements and technical expectations from the job description.
- **score_match:** compares resume evidence against job requirements and calculates an alignment score.
- **review_match:** evaluates whether the score is safe to convert directly into guidance or needs evidence review.
- **evidence_review:** routes low or moderate alignment cases through a guardrail that prevents unsupported claims.
- **generate_resume_guidance:** produces deterministic or LLM-assisted feedback without inventing candidate experience.

## Execution Modes

- **Deterministic fallback:** runs without API keys and generates guidance from structured matching outputs.
- **LLM-assisted synthesis:** uses `langchain-openai` when `OPENAI_API_KEY` is configured. The model receives structured analysis results, not unrestricted instructions to fabricate experience.

## Capabilities

- Resume input through pasted text or `.txt` upload
- Job description input through pasted text or `.txt` upload
- LangGraph node execution trace in the UI
- Skill and requirement extraction
- Synonym normalization for common terms such as `sklearn` and `scikit-learn`
- Match score calculation
- Conditional evidence-review routing for weak or partial matches
- Graph trace events for auditability
- Missing-keyword identification
- Stakeholder-ready report output

## Production Design Notes

This implementation separates deterministic evidence handling from language synthesis. Scoring, gap detection, and safety routing run locally and remain repeatable. Optional LLM synthesis receives structured summaries only, so final wording can improve without changing the factual match result.

In a production hiring or internal mobility workflow, the next additions would be structured resume parsing, calibrated scoring weights by role family, candidate-consent controls, audit logs, and human-review queues for borderline matches.

## Repository Structure

```text
multi-agent-resume-job-match/
|-- app.py
|-- src/
|   |-- __init__.py
|   |-- graph.py
|   |-- schemas.py
|   `-- tools.py
|-- sample_data/
|   |-- job_description.txt
|   `-- resume.txt
|-- .env.example
|-- .gitignore
|-- LICENSE
|-- README.md
`-- requirements.txt
```

## Local Run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Notes

The scoring is heuristic and intended for transparent first-pass review. It should be paired with human judgement for final hiring, screening, or career decisions.
