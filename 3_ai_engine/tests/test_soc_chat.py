import json
import os
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi import HTTPException

from api import main, soc_chat


class SocChatTests(unittest.TestCase):
    def test_chat_language_defaults_to_vietnamese_and_rejects_unknown_languages(self):
        from pydantic import ValidationError
        self.assertEqual(soc_chat.ChatRequest(question="Summary").language, "vi")
        self.assertEqual(soc_chat.ChatRequest(question="Summary", language="en").language, "en")
        with self.assertRaises(ValidationError):
            soc_chat.ChatRequest(question="Summary", language="fr")

    def test_selected_language_is_a_system_instruction_without_changing_event_context(self):
        response = Mock(status_code=200)
        response.json.return_value = {"candidates": [{"content": {"parts": [{"text": "Event #7 requires review."}]}}]}
        context = {"event": {"id": "7", "attack_type": "SQLi"}, "simulation": False}
        for language, instruction in [("vi", "Trả lời bằng tiếng Việt"), ("en", "Reply in English")]:
            with self.subTest(language=language), patch.object(soc_chat.requests, "post", return_value=response) as post, patch.object(soc_chat, "reserve_request"):
                chat = soc_chat.ChatRequest(question="Summarize event #7", language=language)
                soc_chat.generate_answer(("unit-test-key", "unit-test-model"), chat, context)
                payload = post.call_args.kwargs["json"]
                self.assertIn(instruction, payload["systemInstruction"]["parts"][0]["text"])
                sent = json.loads(payload["contents"][0]["parts"][0]["text"])
                self.assertEqual(sent["dashboard"], context)

    def setUp(self):
        soc_chat._recent_calls.clear()
        self.addCleanup(soc_chat._recent_calls.clear)
        self.request = SimpleNamespace(headers={"origin": "http://localhost:3000"})
        self.config = patch.dict(os.environ, {"GEMINI_API_KEY": "unit-test-key", "GEMINI_MODEL": "unit-test-model"})
        self.config.start()
        self.addCleanup(self.config.stop)

    def test_event_query_and_gemini_context_use_only_selected_event_metadata(self):
        response = Mock(status_code=200)
        response.json.return_value = {"candidates": [{"content": {"parts": [{"text": "Sự kiện #7 cần xác minh."}]}}]}
        row = {"id": "7", "classification_status": "UNCLASSIFIED", "client_ip": "test-private-ip",
               "request_uri": "/private?secret=do-not-send", "http_method": "GET"}
        with patch.object(main, "read_log_events", return_value=[row]) as read, patch.object(
            soc_chat.requests, "post", return_value=response,
        ) as post:
            result = main.ask_soc_chat({"question": "Kiểm tra gì?", "event_id": "7",
                                       "previous_questions": ["Tóm tắt sự kiện này"]}, self.request)
        self.assertIn("WHERE r.id = %s", read.call_args.args[0])
        self.assertEqual(read.call_args.args[1], (7,))
        outbound = post.call_args.kwargs
        prompt = json.loads(outbound["json"]["contents"][0]["parts"][0]["text"])
        self.assertEqual(prompt["dashboard"]["event"]["id"], "7")
        self.assertIs(prompt["dashboard"]["simulation"], False)
        self.assertEqual(prompt["previous_questions"], ["Tóm tắt sự kiện này"])
        self.assertNotIn("client_ip", prompt["dashboard"]["event"])
        self.assertNotIn("request_uri", prompt["dashboard"]["event"])
        self.assertEqual(result, {"answer": "Sự kiện #7 cần xác minh."})

    def test_missing_event_and_missing_key_do_not_call_gemini(self):
        with patch.object(main, "read_log_events", return_value=[]), patch.object(soc_chat.requests, "post") as post:
            with self.assertRaises(HTTPException) as missing:
                main.ask_soc_chat({"question": "Tóm tắt sự kiện", "event_id": "999"}, self.request)
            self.assertEqual(missing.exception.detail, "EVENT_NOT_FOUND")
            with patch.dict(os.environ, {"GEMINI_API_KEY": ""}), self.assertRaises(HTTPException) as unconfigured:
                main.ask_soc_chat({"question": "Tóm tắt tổng quan"}, self.request)
            self.assertEqual(unconfigured.exception.detail, "GEMINI_NOT_CONFIGURED")
        post.assert_not_called()

    def test_demo_chat_uses_fixture_metadata_and_skips_database(self):
        event = {"id": "DEMO-007", "attack_type": "XSS", "risk_score": 7, "demo_variant": "XSS lưu trữ"}
        with patch("api.soc_demo.find_event", return_value=event) as find, patch.object(
            main, "read_log_events",
        ) as read, patch.object(soc_chat, "generate_answer", return_value="Ghi chú mô phỏng") as generate:
            result = main.ask_soc_chat({"question": "Nên xử lý gì?", "event_id": "DEMO-007"}, self.request)
        self.assertEqual(result, {"answer": "Ghi chú mô phỏng"})
        find.assert_called_once_with("DEMO-007")
        read.assert_not_called()
        context = generate.call_args.args[2]
        self.assertTrue(context["simulation"])
        self.assertEqual(context["event"]["attack_type"], "XSS")
        self.assertEqual(context["event"]["demo_variant"], "XSS lưu trữ")
        self.assertEqual(len(context["defensive_guidance"]), 3)
        self.assertEqual(context["defensive_guidance"][0][0], "Tìm và cách ly nội dung đã lưu")

    def reply(self, **overrides):
        data = {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "Sự kiện #215 cần xác minh."}]}}]}
        data.update(overrides)
        response = Mock(status_code=200)
        response.json.return_value = data
        return response

    def generate(self):
        return soc_chat.generate_answer(("unit-test-key", "unit-test-model"),
                                        soc_chat.ChatRequest(question="Tóm tắt #215", event_id=215),
                                        {"simulation": False, "event": {"id": "215"}})

    def test_transient_failure_retries_once_with_same_context_and_remaining_timeout(self):
        clock = [0.0]
        busy = Mock(status_code=503)
        replies = iter([busy, self.reply()])
        def post(*args, **kwargs):
            clock[0] += 1
            return next(replies)
        def sleep(seconds):
            clock[0] += seconds
        with patch.object(soc_chat.requests, "post", side_effect=post) as request, patch.object(
            soc_chat.time, "monotonic", side_effect=lambda: clock[0]
        ), patch.object(soc_chat.time, "sleep", side_effect=sleep), patch.object(soc_chat, "reserve_request") as reserve:
            self.assertIn("#215", self.generate())
        self.assertEqual(request.call_count, 2)
        self.assertEqual(reserve.call_count, 2)
        first, second = [call.kwargs for call in request.call_args_list]
        self.assertEqual(first["json"], second["json"])
        self.assertEqual(first["timeout"], (4.0, 18.0))
        self.assertEqual(second["timeout"], (4.0, 16.0))
        self.assertFalse(first["allow_redirects"])
        busy.close.assert_called_once()

    def test_repeated_server_failures_stop_after_two_calls_with_specific_error(self):
        with patch.object(soc_chat.requests, "post", return_value=Mock(status_code=503)) as request, patch.object(soc_chat.time, "sleep"):
            with self.assertRaises(HTTPException) as caught:
                self.generate()
        self.assertEqual((caught.exception.status_code, caught.exception.detail), (503, "GEMINI_BUSY"))
        self.assertEqual(request.call_count, 2)

    def test_no_retry_when_time_budget_is_too_short(self):
        with patch.object(soc_chat.requests, "post", return_value=Mock(status_code=503)) as request, patch.object(
            soc_chat.time, "monotonic", side_effect=[0, 0, 20]
        ), patch.object(soc_chat, "reserve_request"), patch.object(soc_chat.time, "sleep") as sleep:
            with self.assertRaises(HTTPException) as caught:
                self.generate()
        self.assertEqual(caught.exception.detail, "GEMINI_BUSY")
        self.assertEqual(request.call_count, 1)
        sleep.assert_not_called()

    def test_retry_obeys_chat_quota_instead_of_bypassing_it(self):
        with patch.object(soc_chat.requests, "post", return_value=Mock(status_code=503)) as request, patch.object(
            soc_chat, "reserve_request", side_effect=[None, HTTPException(429, "CHAT_LIMIT")]
        ), patch.object(soc_chat.time, "sleep"):
            with self.assertRaises(HTTPException) as caught:
                self.generate()
        self.assertEqual(caught.exception.detail, "CHAT_LIMIT")
        self.assertEqual(request.call_count, 1)

    def test_bad_credentials_and_provider_quota_do_not_retry(self):
        for status, expected in [(400, "GEMINI_CONFIGURATION_ERROR"), (401, "GEMINI_CONFIGURATION_ERROR"),
                                 (403, "GEMINI_CONFIGURATION_ERROR"), (404, "GEMINI_CONFIGURATION_ERROR"), (429, "GEMINI_QUOTA")]:
            with self.subTest(status=status), patch.object(soc_chat.requests, "post", return_value=Mock(status_code=status)) as request:
                with self.assertRaises(HTTPException) as caught:
                    self.generate()
                self.assertEqual(caught.exception.detail, expected)
                self.assertEqual(request.call_count, 1)

    def test_network_failure_retries_but_timeout_has_its_own_error(self):
        with patch.object(soc_chat.requests, "post", side_effect=[soc_chat.requests.ConnectionError("private diagnostic"), self.reply()]) as request, patch.object(soc_chat.time, "sleep"):
            self.assertIn("#215", self.generate())
        self.assertEqual(request.call_count, 2)
        for error, detail, count in [(soc_chat.requests.Timeout("private diagnostic"), "GEMINI_TIMEOUT", 1),
                                     (soc_chat.requests.ConnectionError("private diagnostic"), "GEMINI_NETWORK_ERROR", 2)]:
            with self.subTest(detail=detail), patch.object(soc_chat.requests, "post", side_effect=error) as request, patch.object(soc_chat.time, "sleep"):
                with self.assertRaises(HTTPException) as caught:
                    self.generate()
                self.assertEqual(caught.exception.detail, detail)
                self.assertEqual(request.call_count, count)

    def test_blocked_empty_truncated_and_malformed_replies_are_distinct(self):
        cases = [
            ({"promptFeedback": {"blockReason": "SAFETY"}}, "GEMINI_BLOCKED"),
            ({"candidates": [{"finishReason": "SAFETY"}]}, "GEMINI_BLOCKED"),
            ({"candidates": [{"finishReason": "MAX_TOKENS", "content": {"parts": [{"text": "incomplete"}]}}]}, "GEMINI_OUTPUT_LIMIT"),
            ({"candidates": []}, "GEMINI_EMPTY_RESPONSE"),
            ({"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "hidden", "thought": True}]}}]}, "GEMINI_EMPTY_RESPONSE"),
            ({"candidates": None}, "GEMINI_INVALID_RESPONSE"),
        ]
        for data, expected in cases:
            with self.subTest(expected=expected), patch.object(soc_chat.requests, "post", return_value=self.reply(**data)) as request:
                with self.assertRaises(HTTPException) as caught:
                    self.generate()
                self.assertEqual(caught.exception.detail, expected)
                self.assertEqual(request.call_count, 1)
        invalid = self.reply()
        invalid.json.side_effect = ValueError("provider body may contain secrets")
        with patch.object(soc_chat.requests, "post", return_value=invalid):
            with self.assertRaises(HTTPException) as caught:
                self.generate()
        self.assertEqual(caught.exception.detail, "GEMINI_INVALID_RESPONSE")

    def test_diagnostics_never_log_credentials_questions_or_provider_body(self):
        response = self.reply(candidates=[{"finishReason": "MAX_TOKENS", "content": {"parts": [{"text": "secret provider text"}]}}])
        with patch.object(soc_chat.requests, "post", return_value=response), self.assertLogs(soc_chat.logger, level="WARNING") as logs:
            with self.assertRaises(HTTPException):
                self.generate()
        diagnostic = " ".join(logs.output)
        for sensitive in ("unit-test-key", "Tóm tắt #215", "secret provider text"):
            self.assertNotIn(sensitive, diagnostic)
