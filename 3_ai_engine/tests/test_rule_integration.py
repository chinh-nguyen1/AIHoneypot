import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api import main  # noqa: E402
from api.schemas import AnalysisResponse  # noqa: E402


def envelope(value):
    return json.dumps(
        {"query_params": {"id": value}, "body_params": []},
        separators=(",", ":"),
        ensure_ascii=False,
    )


class RuleIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._saved = (main.model, main.vectorizer)
        main.model = None
        main.vectorizer = None

    def tearDown(self):
        main.model, main.vectorizer = self._saved

    def test_rule_hit_is_classified_even_without_model(self):
        cases = (
            ("SQLi", "1' OR '1'='1"),
            ("XSS", "<script>alert(1)</script>"),
            ("CmdI", "; cat /etc/passwd"),
            ("PathTraversal", "../../../../etc/passwd"),
        )
        for expected, value in cases:
            with self.subTest(expected=expected):
                result = main._predict_local(envelope(value))
                AnalysisResponse(**result)
                self.assertEqual(result["source"], "Local_ML")
                self.assertEqual(result["classification_status"], "CLASSIFIED")
                self.assertEqual(result["attack_type"], expected)
                self.assertEqual(result["confidence"], 1.0)
                self.assertEqual(
                    result["risk_score"], main.LOCAL_RISK_SCORES[expected]
                )

    def test_no_rule_and_no_model_needs_review(self):
        result = main._predict_local(envelope("hello world"))
        AnalysisResponse(**result)
        self.assertEqual(result["classification_status"], "NEEDS_REVIEW")
        self.assertEqual(result["reason"], "MODEL_UNAVAILABLE")


if __name__ == "__main__":
    unittest.main()
