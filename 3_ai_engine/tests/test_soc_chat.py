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
