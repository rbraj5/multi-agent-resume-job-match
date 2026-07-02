# Multi-Agent Resume Job-Match Bot

Multi-Agent Resume Job-Match Bot is a Streamlit application for comparing resume content against a target job description. The workflow breaks the review into focused analysis stages for requirement extraction, resume parsing, match scoring, and improvement recommendations.

## Operational Context

The system supports candidate screening, career-support workflows, and internal review of resume alignment against role requirements. It uses transparent Python heuristics for keyword extraction and scoring, keeping the analysis explainable and reproducible without paid external APIs.

## Agent Workflow

- **Resume Parser:** extracts skills, keywords, and supporting evidence from resume text.
- **Job Requirement Extractor:** identifies role requirements and technical expectations from the job description.
- **Match Scorer:** compares resume evidence against job requirements and calculates an alignment score.
- **Improvement Coach:** produces targeted gap notes and candidate-safe rewrite suggestions.

## Capabilities

- Resume input through pasted text or `.txt` upload
- Job description input through pasted text or `.txt` upload
- Skill and requirement extraction
- Match score calculation
- Missing-keyword identification
- Resume bullet improvement suggestions based on detected gaps

## Repository Structure

```text
multi-agent-resume-job-match/
|-- app.py
|-- sample_data/
|   |-- job_description.txt
|   `-- resume.txt
|-- screenshots/
|   `-- .gitkeep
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

## Usage Flow

1. Launch the Streamlit application.
2. Provide resume text or load the sample resume.
3. Provide a job description or load the sample job description.
4. Review the extracted evidence, match score, and missing requirements.
5. Use the suggested rewrite patterns as a review aid before final resume editing.

## Notes

The current scoring is heuristic and intended for transparent first-pass review. It should be paired with human judgement for final hiring, screening, or career decisions.
