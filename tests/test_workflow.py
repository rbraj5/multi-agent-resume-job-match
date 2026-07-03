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
            [
                "parse_resume",
                "extract_job_requirements",
                "score_match",
                "review_match",
                "evidence_review",
                "generate_resume_guidance",
            ],
        )
        self.assertGreaterEqual(state["match_score"].score, 0)
        self.assertTrue(state["match_review"].requires_evidence_review)
        self.assertGreaterEqual(len(state["trace_events"]), 5)
        self.assertIn("Resume Job-Match Report", state["guidance"].report)

    def test_strong_match_skips_evidence_review(self) -> None:
        resume = """
        Skills: Python, SQL, pandas, scikit-learn, Git, model evaluation, feature engineering, dashboarding.
        Experience:
        - Built supervised learning workflows with Python, pandas, scikit-learn, feature engineering, and model evaluation.
        - Delivered dashboarding and SQL validation work using Git-controlled code.
        """
        job = "Need Python, SQL, pandas, scikit-learn, Git, model evaluation, feature engineering, dashboarding."

        state = run_resume_match_workflow(resume, job)

        self.assertNotIn("evidence_review", state["completed_nodes"])
        self.assertFalse(state["match_review"].requires_evidence_review)
        self.assertGreaterEqual(state["match_score"].score, 70)

    def test_synonym_matching_canonicalizes_sklearn(self) -> None:
        state = run_resume_match_workflow(
            "Experience:\n- Built ML models with sklearn and Python.",
            "Need scikit-learn and machine learning experience.",
        )

        self.assertIn("scikit-learn", state["match_score"].matched_terms)
        self.assertIn("machine learning", state["match_score"].matched_terms)

    def test_low_match_requires_review(self) -> None:
        state = run_resume_match_workflow(
            "Experience:\n- Managed retail customer service handovers.",
            "Need Python, SQL, pandas, scikit-learn, and model evaluation.",
        )

        self.assertTrue(state["match_review"].requires_evidence_review)
        self.assertIn("evidence_review", state["completed_nodes"])
        self.assertLess(state["match_score"].score, 50)


if __name__ == "__main__":
    unittest.main()
