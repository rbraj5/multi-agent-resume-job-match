# Multi-Agent Resume Job-Match Bot

## Overview
Multi-Agent Resume Job-Match Bot is a production-ready local container service for evidence-based resume-to-role alignment. It combines LangGraph orchestration, deterministic matching tools, Pydantic validation, FastAPI backend integration, Docker packaging, and optional LangChain/OpenAI synthesis.

The service does not make hiring decisions. It identifies alignment evidence, missing requirements, and safe improvement guidance without inventing candidate experience.

## Production Use Case
The application supports career coaching, internal mobility review, and recruiter enablement workflows where consistent resume-to-job analysis is useful. It extracts resume terms, extracts job requirements, scores alignment, routes weak matches through an evidence-review guardrail, and generates structured guidance.

## Architecture
- FastAPI exposes the workflow as a service API with OpenAPI documentation at `/docs`.
- LangGraph controls state and conditional evidence-review routing.
- Deterministic tools perform term extraction, synonym normalization, scoring, and safety checks.
- Pydantic validates API requests and structures responses.
- Docker packages the API as a production-ready local container.
- Trace events, completed nodes, request IDs, and warnings provide lightweight observability.
- LangSmith tracing can be enabled through environment variables when needed.

## LangGraph Workflow
```text
parse_resume -> extract_job_requirements -> score_match -> review_match
review_match -> evidence_review? -> generate_resume_guidance
```

- `parse_resume`: extracts skills, keywords, and supporting evidence from resume text.
- `extract_job_requirements`: identifies role requirements and technical expectations from the job description.
- `score_match`: compares resume evidence against job requirements and calculates alignment.
- `review_match`: decides whether guidance can be generated directly or needs evidence review.
- `evidence_review`: routes low or partial matches through a guardrail against unsupported claims.
- `generate_resume_guidance`: produces deterministic or LLM-assisted feedback without inventing experience.

## API Usage
Run locally, then open the interactive API docs:

```powershell
http://localhost:8000/docs
```

Health and metadata:

```powershell
curl http://localhost:8000/health
curl http://localhost:8000/ready
curl http://localhost:8000/metadata
```

Workflow request:

```powershell
$resume = Get-Content .\sample_data\resume.txt -Raw
$job = Get-Content .\sample_data\job_description.txt -Raw
$body = @{ resume_text = $resume; job_text = $job } | ConvertTo-Json
curl -X POST http://localhost:8000/workflow -H "Content-Type: application/json" -d $body
```

The response includes `request_id`, `execution_mode`, `completed_nodes`, `trace_events`, `resume_analysis`, `job_analysis`, `match_score`, `match_review`, `guidance`, and `warnings`.

## Docker Run
Build and run the API container locally:

```powershell
docker build -t multi-agent-resume-job-match:local .
docker run --rm -p 8000:8000 --env-file .env.example multi-agent-resume-job-match:local
```

The Docker health check calls `/health`. The container starts the API with:

```powershell
uvicorn src.api:app --host 0.0.0.0 --port 8000
```

## Local Streamlit/CLI Demo
The production API does not replace the Streamlit demo.

```powershell
streamlit run app.py
```

## Configuration
Use `.env.example` as the configuration template:

```text
APP_ENV=local
APP_VERSION=0.1.0
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
LANGSMITH_TRACING=false
LANGSMITH_API_KEY=
LOG_LEVEL=INFO
```

No OpenAI or LangSmith configuration is required for deterministic operation. Do not commit secrets or cloud credentials.

## Testing
Run local checks:

```powershell
python -m compileall .
python -m unittest discover -s tests
docker build -t multi-agent-resume-job-match:local .
```

The test suite includes workflow tests, FastAPI endpoint tests, and README contract tests that enforce the required documentation structure.

## Azure Container Apps Deployment Path
This repo is Azure Container Apps ready, but no cloud deployment is required for the local demo.

Example deployment path:

```powershell
az group create --name rg-agentic-ai-demo --location uksouth
az containerapp env create --name cae-agentic-ai-demo --resource-group rg-agentic-ai-demo --location uksouth
az containerapp create `
  --name resume-job-match-api `
  --resource-group rg-agentic-ai-demo `
  --environment cae-agentic-ai-demo `
  --image <registry>/multi-agent-resume-job-match:latest `
  --target-port 8000 `
  --ingress external `
  --env-vars APP_ENV=azure APP_VERSION=0.1.0 LOG_LEVEL=INFO
```

Configure secrets such as `OPENAI_API_KEY` through Azure Container Apps secret management, not in source control.

## Production Readiness Notes
- FastAPI backend available.
- Docker image buildable.
- Health and readiness endpoints available.
- Pydantic request/response validation.
- Deterministic fallback without API key.
- Optional LangChain/OpenAI synthesis.
- Trace events returned in API responses.
- CI validates compile/tests/Docker build.
- Azure Container Apps deployment path documented.

## Limitations and Next Steps
- Authentication and rate limiting are not implemented.
- Uploaded resume and job text are processed per request and are not persisted.
- Azure deployment commands are documented but not executed here.
- Future extensions would add structured resume parsing, calibrated role-specific weights, candidate-consent controls, audit logs, and human-review queues for borderline matches.
