import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api import llm_escalation as llm  # noqa: E402

ENV = {
    "AI_LLM_ESCALATION": "1",
    "GEMINI_API_KEY": "test-key-123",
    "GEMINI_MODEL": "test-model",
    "AI_LLM_MAX_PER_MINUTE": "5",
    "AI_LLM_MAX_PER_DAY": "200",
}
POST = "api.llm_escalation.requests.post"


def reply(text, status=200):
    response = MagicMock()
    response.status_code = status
    response.json.return_value = {"candidates": [{"content": {"parts": [{"text": text}]}}]}
    return response


def verdict_json(label, confidence):
    return json.dumps({"label": label, "confidence": confidence})


class LlmEscalationTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, ENV)
        env.start()
        self.addCleanup(env.stop)
        llm.reset_state()
        self.addCleanup(llm.reset_state)

    def test_disabled_configurations_never_call_the_api(self):
        for overrides in (
            {"AI_LLM_ESCALATION": "0"},
            {"GEMINI_API_KEY": ""},
            {"GEMINI_API_KEY": "YOUR_GEMINI_API_KEY"},
            {"GEMINI_MODEL": ""},
            {"GEMINI_MODEL": "bad/model"},
        ):
            with self.subTest(overrides=overrides):
                with patch.dict(os.environ, overrides), patch(POST) as post:
                    self.assertIsNone(llm.classify("1 OR 3>2"))
                    post.assert_not_called()

    def test_attack_verdict_is_returned_and_key_stays_out_of_the_url(self):
        with patch(POST, return_value=reply(verdict_json("SQLi", 0.93))) as post:
            self.assertEqual(llm.classify("1 OR 3>2"), ("SQLi", 0.93))
        args, kwargs = post.call_args
        self.assertIn("test-model", args[0])
        self.assertNotIn("test-key-123", args[0])
        self.assertEqual(kwargs["headers"]["x-goog-api-key"], "test-key-123")

    def test_fenced_json_is_accepted(self):
        text = "```json\n" + verdict_json("XSS", 0.9) + "\n```"
        with patch(POST, return_value=reply(text)):
            self.assertEqual(llm.classify("<x onclick=1>"), ("XSS", 0.9))

    def test_non_attack_or_low_confidence_verdicts_change_nothing(self):
        for label, confidence in (("Normal", 0.99), ("Unclear", 0.9), ("SQLi", 0.6)):
            with self.subTest(label=label, confidence=confidence):
                llm.reset_state()
                with patch(POST, return_value=reply(verdict_json(label, confidence))):
                    self.assertIsNone(llm.classify("payload %s'" % label))

    def test_invalid_replies_are_rejected(self):
        for text in (
            "not json",
            "[]",
            verdict_json("RCE", 0.99),
            '{"label":"SQLi","confidence":"high"}',
            '{"label":"SQLi","confidence":true}',
            '{"label":"SQLi","confidence":1.5}',
            '{"label":"SQLi"}',
        ):
            with self.subTest(text=text):
                llm.reset_state()
                with patch(POST, return_value=reply(text)):
                    self.assertIsNone(llm.classify("x'"))

    def test_provider_errors_return_none(self):
        with patch(POST, return_value=reply("", status=429)):
            self.assertIsNone(llm.classify("a'"))
        llm.reset_state()
        with patch(POST, side_effect=requests.ConnectionError("down")):
            self.assertIsNone(llm.classify("b'"))
        llm.reset_state()
        broken = MagicMock()
        broken.status_code = 200
        broken.json.side_effect = ValueError("bad json")
        with patch(POST, return_value=broken):
            self.assertIsNone(llm.classify("c'"))

    def test_identical_payloads_are_cached_including_negative_verdicts(self):
        with patch(POST, return_value=reply(verdict_json("SQLi", 0.95))) as post:
            llm.classify("a'b")
            llm.classify("a'b")
            self.assertEqual(post.call_count, 1)
        with patch(POST, return_value=reply(verdict_json("Normal", 0.95))) as post:
            self.assertIsNone(llm.classify("c'd"))
            self.assertIsNone(llm.classify("c'd"))
            self.assertEqual(post.call_count, 1)

    def test_failures_are_not_cached(self):
        with patch(POST, side_effect=[reply("", 404), reply(verdict_json("XSS", 0.9))]) as post:
            self.assertIsNone(llm.classify("<x>"))
            self.assertEqual(llm.classify("<x>"), ("XSS", 0.9))
            self.assertEqual(post.call_count, 2)

    def test_per_minute_budget(self):
        with patch.dict(os.environ, {"AI_LLM_MAX_PER_MINUTE": "2"}), patch(
            POST, return_value=reply(verdict_json("SQLi", 0.9))
        ) as post:
            self.assertIsNotNone(llm.classify("p1'"))
            self.assertIsNotNone(llm.classify("p2'"))
            self.assertIsNone(llm.classify("p3'"))
            self.assertEqual(post.call_count, 2)

    def test_circuit_breaker_pauses_after_repeated_failures(self):
        with patch(POST, return_value=reply("", status=404)) as post:
            for i in range(llm.BREAKER_FAILURES):
                self.assertIsNone(llm.classify("x%d'" % i))
            self.assertEqual(post.call_count, llm.BREAKER_FAILURES)
            self.assertIsNone(llm.classify("another'"))
            self.assertEqual(post.call_count, llm.BREAKER_FAILURES)

    def test_one_quick_retry_after_a_5xx(self):
        with patch("api.llm_escalation.time.sleep") as sleep, patch(
            POST, side_effect=[reply("", 503), reply(verdict_json("SQLi", 0.9))]
        ) as post:
            self.assertEqual(llm.classify("r1'"), ("SQLi", 0.9))
        self.assertEqual(post.call_count, 2)
        sleep.assert_called_once()

    def test_retry_is_limited_to_one_attempt(self):
        with patch("api.llm_escalation.time.sleep"), patch(
            POST, return_value=reply("", 503)
        ) as post:
            self.assertIsNone(llm.classify("r2'"))
        self.assertEqual(post.call_count, 2)

    def test_no_retry_for_client_errors(self):
        for status in (400, 401, 403, 404, 429):
            with self.subTest(status=status):
                llm.reset_state()
                with patch(POST, return_value=reply("", status)) as post:
                    self.assertIsNone(llm.classify("r3'"))
                    self.assertEqual(post.call_count, 1)

    def test_retry_respects_the_minute_budget(self):
        with patch.dict(os.environ, {"AI_LLM_MAX_PER_MINUTE": "1"}), patch(
            "api.llm_escalation.time.sleep"
        ), patch(POST, return_value=reply("", 503)) as post:
            self.assertIsNone(llm.classify("r4'"))
        self.assertEqual(post.call_count, 1)

    def test_payload_is_truncated_before_sending(self):
        with patch(POST, return_value=reply(verdict_json("SQLi", 0.9))) as post:
            llm.classify("A'" * 5000)
        sent = post.call_args.kwargs["json"]["contents"][0]["parts"][0]["text"]
        self.assertLess(len(sent), llm.MAX_PAYLOAD_CHARS + 100)


if __name__ == "__main__":
    unittest.main()
