import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.gate import should_escalate  # noqa: E402


def envelope(value):
    return json.dumps(
        {"query_params": {"q": value}, "body_params": []},
        separators=(",", ":"),
        ensure_ascii=False,
    )


ESCALATE = [
    "1 OR 3>2", "1 AND 5 BETWEEN 1 AND 9", "' OR id IN (1,2,3)--", "admin' OR 1 IS NOT NULL",
    "1 OR TRUE", "|id", "; w", "&& uptime", "{cat,/etc/passwd}", "ca''t /etc/passwd",
    "<svg/onload=alert`1`>", "//etc//passwd", "..././..././etc/passwd", "db.php",
]
SKIP = [
    "hello world", "iphone 15 case", "Nguyen Thi B", "samsung galaxy s24 ultra",
    "Great product, fast shipping", "Delivery to Ho Chi Minh City please",
    "xin chao, shop con hang khong?", "ao thun nam size L mau den",
    "Tôi muốn đổi trả đơn hàng 8841", "I'm looking for a gift",
]


class GateTests(unittest.TestCase):
    def test_unusual_payloads_are_escalated(self):
        for value in ESCALATE:
            for form in (value, envelope(value)):
                with self.subTest(value=value, form=form[:20]):
                    self.assertTrue(should_escalate(form))

    def test_plain_text_is_not_escalated(self):
        for value in SKIP:
            for form in (value, envelope(value)):
                with self.subTest(value=value, form=form[:20]):
                    self.assertFalse(should_escalate(form))

    def test_empty_and_non_string_input(self):
        for value in (None, "", "   ", 123):
            with self.subTest(value=value):
                self.assertFalse(should_escalate(value))
        self.assertFalse(should_escalate('{"query_params":[],"body_params":[]}'))


if __name__ == "__main__":
    unittest.main()
