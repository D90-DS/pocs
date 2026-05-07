from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from run_prior_auth_demo import run  # noqa: E402


class PriorAuthDemoTests(unittest.TestCase):
    def test_happy_fixture_meets_policy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = run("happy", Path("data/prior_auth"), Path(tmp))

        decision = result["decision"]
        self.assertEqual(decision["recommendation"], "meets_policy_criteria")
        self.assertEqual(decision["missing_documentation"], [])
        self.assertIn("policy_lumbar_mri_001", decision["evidence_ids"])

    def test_missing_fixture_requests_documentation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = run("missing", Path("data/prior_auth"), Path(tmp))

        decision = result["decision"]
        self.assertEqual(decision["recommendation"], "insufficient_evidence")
        self.assertIn("conservative_therapy_weeks", decision["missing_documentation"])
        self.assertIn("policy_lumbar_mri_001", decision["evidence_ids"])

    def test_run_writes_jsonl_log(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = run("happy", Path("data/prior_auth"), Path(tmp))
            log_path = Path(result["log_path"])
            self.assertTrue(log_path.exists())
            self.assertIn("meets_policy_criteria", log_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
