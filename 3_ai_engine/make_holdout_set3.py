"""Holdout v3: fresh Normal phrasing + deliberately hard attacks. Never train on it."""
import csv
import json

NORMAL = [
    "Giao hàng giờ hành chính nhé, cảm ơn shop",
    "Hi, I'd like to change the shipping address for order 55231 to 12 Pasteur St.",
    "Looking for a birthday gift for my 7-year-old nephew (likes dinosaurs)",
    "Is the blue one available in XL? If not, L is fine.",
    "Receipt for invoice INV-2026-0042 please", "Wireless mouse, 2.4GHz, USB receiver",
    "tai nghe chống ồn dưới 2 triệu", "How much is shipping to Da Nang?",
    "Name on card: Tran Thi Mai", "Table for 4 at 7:30pm, near the window",
    "Can I get a refund? The item arrived damaged.", "40% off - is that valid with the coupon?",
    "Dear support team, I forgot my password.", "Why did my package go to the wrong address?",
    "Do you have this in size 42?", "The code SPRING-25 doesn't work",
    "Looking for: c++ primer plus (5th edition)", "http://localhost:3000/dashboard",
    "Room 402, Building B, 25 Ly Thuong Kiet", "Is this product authentic or fake?",
    "Bán áo khoác nam size XL giá 350k", "how do I update my billing info?",
    "My account was locked after 3 attempts", "select your preferred language",
    "Union Square, New York - nearby hotels", "Eat, pray, love (book)",
    "Ship to: Mr. Smith; Flat 2; 10 Baker Street", "Test order please ignore",
    "date: 2026/11/20 - 2026/11/25", "price range 100-500",
    "A/B testing tools for small shops", "Can you drop me an invoice by email?",
    "update on my order #77001?", "R&D department contact", "q&a about warranty",
    "how to type Vietnamese on windows", "What is the net weight of 1 box?",
    "bash cookbook (O'Reilly)", "echo chamber effect essay", "id badge holder lanyard",
    "I can't login - the page shows error 500", "rock; paper; scissors game",
    "5 stars!!! would recommend", "Admin panel is slow today, can you check?",
    "password reset email not arriving", "what's the difference between ssd and hdd?",
    "sql course for beginners", "html tutorial: how to use the script tag",
    "cmd shortcut keys list", "linux commands cheat sheet (cat, ls, grep)",
    "drop table lamp for living room", "update statement of account please",
    "delete duplicate photos app", "union of sets in math homework",
    "path to wellness: yoga for beginners", "Thanks a lot, the parcel arrived early!",
    "I'd like a quote for 200 units, delivery to HCMC in December",
    "Do you ship to Canada? (V6B 1A1)", "SIM 4G data plan 30GB/month under 200k",
    "Cho mình hỏi sản phẩm này còn bảo hành không ạ?",
]
SQLI = [
    "1 OR 3>2", "1' OR 'ab'>'aa", "1 AND 5 BETWEEN 1 AND 9", "' OR id IN (1,2,3)--",
    "1' XOR 1=1 --", "admin' OR 1 IS NOT NULL", "1 OR TRUE", "' OR 1 REGEXP 1 --",
]
XSS = [
    "<svg/onload=alert`1`>", "<img src=x onerror=top['al'+'ert'](1)>",
    "<iframe src=//evil.example>", "<a href=\"data:text/html,<b>x</b>\">k</a>",
    "<input onfocus=alert(1) autofocus>", "<body background=javascript:alert(1)>",
    "<script>/*</script><img src onerror=alert(1)>", "<x onclick=alert(1)>click",
]
CMDI = [
    "|id", "{cat,/etc/passwd}", "ca''t /etc/passwd", "; w", "&& uptime", "| who",
    "%0a/usr/bin/whoami", "; df -h",
]
PATH = [
    "..././..././etc/passwd", "/etc/./passwd", "//etc//passwd",
    "%2e%2e%2f%2e%2e%2fwindows/win.ini", "..%255c..%255cboot.ini",
    "\\\\localhost\\c$\\windows\\win.ini", "/etc/passwd#.jpg", "static/..%2f..%2fetc/hosts",
]
KEYS = ["q", "item", "search", "name", "id", "page"]


def envelope(value, i):
    key = KEYS[i % len(KEYS)]
    if i % 4 == 2:
        data = {"query_params": [], "body_params": {key: value}}
    else:
        data = {"query_params": {key: value}, "body_params": []}
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False)


with open(r"3_ai_engine\data\holdout\holdout3.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["payload", "label"])
    for label, values in (("Normal", NORMAL), ("SQLi", SQLI), ("XSS", XSS),
                          ("CmdI", CMDI), ("PathTraversal", PATH)):
        for i, value in enumerate(values):
            writer.writerow([envelope(value, i), label])
print("holdout3 written")
