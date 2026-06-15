# Multi-Agent Resume Job-Match Bot

A Streamlit app that compares a resume with a job description using a small multi-agent workflow.

Agents:

- Resume Parser
- Job Requirement Extractor
- Match Scorer
- Improvement Coach

The project works in demo mode without paid APIs. It uses readable Python heuristics for keyword extraction, scoring, and feedback.

## Features

- Paste resume text or upload a `.txt` resume
- Paste a job description
- Extract skills and requirements
- Calculate a match score
- Identify missing keywords
- Generate improved resume bullet suggestions

## Project Structure

```text
multi-agent-resume-job-match/
├── app.py
├── sample_data/
│   ├── job_description.txt
│   └── resume.txt
├── screenshots/
│   └── .gitkeep
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Usage

1. Start the app.
2. Paste or load a resume.
3. Paste or load a job description.
4. Review the agent outputs.
5. Use the suggested bullet rewrites to improve the resume.

