from __future__ import annotations

import os
import unittest
from pathlib import Path

from src.graph import run_resume_match_workflow


class ResumeMatchWorkflowTest(unittest.TestCase):
    def setUp(self) -> None:
        os.environ.pop("OPENAI_API_KEY", None)

    def test_sample_resume_match_runs_in_deterministic_mode(self) -> None:
        state = run_resume_match_workflow(
            Path("sample_data/resume.txt").read_text(encoding="utf-8"),
            Path("sample_data/job_description.txt").read_text(encoding="utf-8"),
        )

        self.assertEqual(state["execution_mode"], "Deterministic fallback")
        self.assertEqual(
            state["completed_nodes"],
            ["parse_resume", "extract_job_requirements", "score_match", "generate_resume_guidance"],
        )
        self.assertGreaterEqual(state["match_score"].score, 0)
        self.assertIn("Resume Job-Match Report", state["guidance"].report)


if __name__ == "__main__":
    unittest.main()
