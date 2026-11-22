import json
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api import main  # noqa: E402
from api.schemas import AnalysisResponse  # noqa: E402

CLASSIFY = "api.llm_escalation.classify"


def envelope(value):
    return json.dumps(
        {"query_params": {"q": value}, "body_params": []},
        separators=(",", ":"),
        ensure_ascii=False,
    )


class LlmWiringTests(unittest.TestCase):
    def setUp(self):
        self._saved = (main.model, main.vectorizer)
        main.model = None
        main.vectorizer = None
        env = patch.dict(os.environ, {"AI_LLM_ESCALATION": "1"})
        env.start()
        self.addCleanup(env.stop)

    def tearDown(self):
        main.model, main.vectorizer = self._saved

    def analyze(self, value):
        return main.analyze(SimpleNamespace(payload=envelope(value)))

    def test_gemini_verdict_upgrades_a_suspicious_review_payload(self):
        with patch(CLASSIFY, return_value=("SQLi", 0.91)) as classify:
            result = self.analyze("1 OR 3>2")
        classify.assert_called_once()
        AnalysisResponse(**result)
        self.assertEqual(result["source"], "Cloud_Gemini_LLM")
        self.assertEqual(result["classification_status"], "CLASSIFIED")
        self.assertEqual(result["attack_type"], "SQLi")
        self.assertEqual(result["confidence"], 0.91)
        self.assertEqual(result["risk_score"], main.LOCAL_RISK_SCORES["SQLi"])
        self.assertTrue(result["recommendation"].startswith("Escalated to Gemini."))

    def test_no_verdict_keeps_the_local_review_result(self):
        with patch(CLASSIFY, return_value=None):
            result = self.analyze("1 OR 3>2")
        AnalysisResponse(**result)
        self.assertEqual(result["source"], "Local_ML")
        self.assertEqual(result["classification_status"], "NEEDS_REVIEW")

    def test_provider_exception_never_breaks_analyze(self):
        with patch(CLASSIFY, side_effect=RuntimeError("boom")):
            result = self.analyze("1 OR 3>2")
        self.assertEqual(result["classification_status"], "NEEDS_REVIEW")

    def test_plain_text_is_not_sent_to_gemini(self):
        with patch(CLASSIFY) as classify:
            result = self.analyze("hello world")
        classify.assert_not_called()
        self.assertEqual(result["classification_status"], "NEEDS_REVIEW")

    def test_rule_hits_are_not_sent_to_gemini(self):
        with patch(CLASSIFY) as classify:
            result = self.analyze("1' OR '1'='1")
        classify.assert_not_called()
        self.assertEqual(result["source"], "Local_ML")
        self.assertEqual(result["classification_status"], "CLASSIFIED")

    def test_switch_off_means_no_calls(self):
        with patch.dict(os.environ, {"AI_LLM_ESCALATION": "0"}), patch(CLASSIFY) as classify:
            result = self.analyze("1 OR 3>2")
        classify.assert_not_called()
        self.assertEqual(result["classification_status"], "NEEDS_REVIEW")


if __name__ == "__main__":
    unittest.main()
