from __future__ import annotations

import os
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from src.api import app


class ResumeMatchApiTest(unittest.TestCase):
    def setUp(self) -> None:
        os.environ.pop("OPENAI_API_KEY", None)
        self.client = TestClient(app)

    def test_health_ready_and_metadata(self) -> None:
        self.assertEqual(self.client.get("/health").status_code, 200)
        self.assertEqual(self.client.get("/ready").status_code, 200)
        metadata = self.client.get("/metadata").json()
        self.assertIn("review_match", metadata["workflow_nodes"])
        self.assertIn("Deterministic fallback", metadata["execution_modes"])

    def test_workflow_returns_structured_response(self) -> None:
        response = self.client.post(
            "/workflow",
            json={
                "resume_text": Path("sample_data/resume.txt").read_text(encoding="utf-8"),
                "job_text": Path("sample_data/job_description.txt").read_text(encoding="utf-8"),
            },
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["execution_mode"], "Deterministic fallback")
        self.assertIn("request_id", payload)
        self.assertIn("review_match", payload["completed_nodes"])
        self.assertIn("match_review", payload)
        self.assertIn("guidance", payload)

    def test_invalid_payload_is_rejected(self) -> None:
        self.assertEqual(self.client.post("/workflow", json={"resume_text": "", "job_text": "Need Python"}).status_code, 422)


if __name__ == "__main__":
    unittest.main()
