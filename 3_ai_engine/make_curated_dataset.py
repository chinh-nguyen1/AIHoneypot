"""Build data/raw/dataset_curated.csv (textbook attacks + realistic Normal)."""
import csv
import json
import random
from pathlib import Path
from urllib.parse import quote, quote_plus

random.seed(2026)
OUT = Path(__file__).resolve().parent / "data" / "raw" / "dataset_curated.csv"
N_PER_CLASS = 160

# Kept OUT of training on purpose: used afterwards as a small sanity test.
HOLDOUT = {
    "1' OR '1'='1",
    "1 UNION SELECT username,password FROM users--",
    "; cat /etc/passwd",
    "1; cat /etc/passwd",
    "ping -c 1 127.0.0.1 && id",
    "<script>alert(1)</script>",
    "<script>alert('XSS_TEST')</script>",
    "../../../../etc/passwd",
    "hello world",
    "iPhone 15 case",
}

KEYS = ["id", "q", "search", "page", "file", "cmd", "item", "username",
        "name", "query", "s", "category", "ref", "url", "product"]
BODY_KEYS = ["username", "comment", "message", "q", "name", "email", "search"]

# ---------------- SQLi ----------------
SQLI_TAILS = [
    "' OR '1'='1' --", "' OR 1=1--", "' OR 1=1#", "' OR 'a'='a", "admin'--",
    "admin' #", "' OR ''='", "1 OR 1=1", "1' AND '1'='1",
    "' UNION SELECT NULL,username,password FROM users--",
    "' UNION SELECT 1,2,3--", "1 UNION SELECT 1,2,3--",
    "1 UNION ALL SELECT table_name,NULL FROM information_schema.tables--",
    "'; DROP TABLE users;--", "1; SELECT * FROM users",
    "' AND SLEEP(5)--", "1' AND SLEEP(5)#",
    "1 AND (SELECT COUNT(*) FROM users)>0",
    "' OR EXISTS(SELECT * FROM users)--", "1' ORDER BY 3--",
    "\" OR \"1\"=\"1", "') OR ('1'='1", "'; WAITFOR DELAY '0:0:5'--",
    "' HAVING 1=1--", "1 AND 1=CONVERT(int,(SELECT @@version))--",
    "' OR 1=1 LIMIT 1--",
    "1' AND ASCII(SUBSTRING((SELECT database()),1,1))>64--",
]
SQLI_PREFIX = ["", "1", "42", "7", "abc", "admin", "test", "john", "0"]


def mutate_sql(s):
    r = random.random()
    if r < 0.20:
        return s.lower()
    if r < 0.35:
        return s.upper()
    if r < 0.45:
        return s.replace(" ", "/**/")
    if r < 0.55:
        return s.replace(" ", "+")
    return s


def gen_sqli():
    return mutate_sql(random.choice(SQLI_PREFIX) + random.choice(SQLI_TAILS))


# ---------------- XSS ----------------
XSS_FIXED = [
    "<script>alert(document.cookie)</script>", "<script>alert('xss')</script>",
    "<ScRiPt>alert(1)</ScRiPt>", "<script>alert(document.domain)</script>",
    "<iframe src=\"javascript:alert(1)\"></iframe>",
    "<a href=\"javascript:alert(1)\">click</a>", "javascript:alert(1)",
    "<svg/onload=alert(1)>", "<details open ontoggle=alert(1)>",
    "<marquee onstart=alert(1)>", "<input onfocus=alert(1) autofocus>",
    "<body onload=alert('XSS')>", "<script>confirm(1)</script>",
    "<script>prompt(1)</script>",
]
XSS_TAGS = ["img", "svg", "body", "input", "div", "a", "video", "audio",
            "button", "iframe", "p", "span"]
XSS_EVENTS = ["onerror", "onload", "onclick", "onmouseover", "onfocus",
              "onmouseenter", "onmouseout"]
XSS_ARGS = ["1", "'XSS'", "document.cookie", "document.domain"]
XSS_PREFIX = ["", "\">", "'>", "</title>", "</textarea>"]


def gen_xss():
    prefix = random.choice(XSS_PREFIX)
    if random.random() < 0.3:
        return prefix + random.choice(XSS_FIXED)
    tag = random.choice(XSS_TAGS)
    src = " src=x" if tag in ("img", "video", "audio", "iframe") else ""
    qt = random.choice(["", '"'])
    call = "alert(" + random.choice(XSS_ARGS) + ")"
    return (prefix + "<" + tag + src + " " + random.choice(XSS_EVENTS)
            + "=" + qt + call + qt + ">")


# ---------------- CmdI ----------------
CMD_BASE = ["", "1", "127.0.0.1", "test", "example.com", "file.txt", "8.8.8.8"]
CMD_SEP = [";", "|", "&&", "||", "&", "\n"]
CMD_CMDS = ["ls", "ls -la", "id", "whoami", "pwd", "uname -a",
            "cat /etc/passwd", "cat /etc/hostname", "cat /etc/shadow",
            "ping -c 1 127.0.0.1", "sleep 5", "echo test", "echo vulnerable",
            "env", "ls -la /tmp", "netstat -an", "ifconfig", "ps aux",
            "hostname", "date", "curl http://example.com/"]


def gen_cmdi():
    base = random.choice(CMD_BASE)
    cmd = random.choice(CMD_CMDS)
    r = random.random()
    if r < 0.15:
        return base + "$(" + cmd + ")"
    if r < 0.25:
        return base + "`" + cmd + "`"
    return base + random.choice(CMD_SEP) + random.choice(["", " "]) + cmd


# ---------------- PathTraversal ----------------
PT_UP = ["../", "..\\", "....//", "..%2f", "%2e%2e%2f", "%2e%2e/", "..%5c",
         "%252e%252e%252f", "..;/", ".%2e/"]
PT_TARGETS = ["etc/passwd", "etc/shadow", "etc/hosts", "etc/hostname",
              "windows/win.ini", "boot.ini", "proc/self/environ",
              "var/log/apache2/access.log",
              "windows/system32/drivers/etc/hosts",
              "var/www/html/config.php", "root/.bash_history", "etc/issue"]
PT_ABS = ["/etc/passwd", "/etc/shadow", "/etc/hosts", "C:\\Windows\\win.ini",
          "C:\\boot.ini", "file:///etc/passwd", "/proc/self/environ",
          "/var/log/auth.log"]
PT_END = ["", "", "%00", "%00.jpg"]


def gen_pt():
    if random.random() < 0.2:
        return random.choice(PT_ABS) + random.choice(PT_END)
    up = random.choice(PT_UP) * random.randint(1, 8)
    tail = random.choice(PT_TARGETS)
    if "\\" in up:
        tail = tail.replace("/", "\\")
    return up + tail + random.choice(PT_END)


# ---------------- Normal ----------------
NAMES = ["Nguyen Van An", "Tran Thi Binh", "Le Hoang Nam", "John Smith",
         "Maria Garcia", "O'Brien", "D'Angelo", "Anna-Marie Lopez",
         "Pham Minh Chau", "Kim Ji-woo", "Mohamed Ali", "Sarah O'Connor"]
FIRST = ["an", "binh", "chau", "nam", "lan", "huy", "mai", "tuan"]
WORDS = [
    "red running shoes", "laptop stand", "wireless mouse", "coffee beans 1kg",
    "usb c cable", "phone case", "rock & roll t-shirt", "c++ programming book",
    "price < 100", "price > 50", "50% off", "AT&T router", "sale/clearance",
    "men's shirt", "women's jacket size M", "how to cook pho",
    "weather in Hanoi", "ao dai", "banh mi recipe", "2+2", "select a size",
    "select your country", "drop shipping guide", "update my profile",
    "delete my account", "insert coin slot toy", "best cat food",
    "ping pong paddle", "echo dot speaker", "sleep tracker app",
    "id card holder", "list of files", "user manual", "union station tickets",
    "order by date", "table lamp", "script writing course",
    "alert system for home", "image gallery", "javascript tutorial",
]
PATHS_OK = ["images/logo.png", "css/style.css", "docs/readme.txt",
            "about.html", "products/shoes/red.jpg", "uploads/avatar_42.png",
            "index.php", "download/report.pdf", "assets/js/app.js",
            "blog/2026/11/post.html"]
SENTENCES = ["I would like to order two items", "Please call me back tomorrow",
             "Great product, fast shipping", "Cam on ban rat nhieu",
             "Toi muon doi size", "Can you recommend a good laptop?",
             "Delivery to Ho Chi Minh City please", "Thanks!"]


def gen_normal():
    r = random.random()
    if r < 0.40:
        return random.choice(WORDS)
    if r < 0.50:
        return str(random.randint(1, 99999))
    if r < 0.60:
        return random.choice(NAMES)
    if r < 0.70:
        return "%s%d@%s" % (random.choice(FIRST), random.randint(1, 99),
                            random.choice(["example.com", "mail.vn", "gmail.com"]))
    if r < 0.78:
        return random.choice(PATHS_OK)
    if r < 0.86:
        return random.choice(["SKU-%d" % random.randint(1000, 9999),
                              "2026-%02d-%02d" % (random.randint(1, 12), random.randint(1, 28)),
                              "09%d" % random.randint(10000000, 99999999)])
    if r < 0.93:
        return "%s %d" % (random.choice(WORDS), random.randint(1, 99))
    return random.choice(SENTENCES)


# ---------------- common ----------------
def encode(raw):
    r = random.random()
    if r < 0.25:
        return quote(raw, safe="")
    if r < 0.35:
        return quote_plus(raw)
    return raw


def wrap(value):
    if random.random() < 0.8:
        env = {"query_params": {random.choice(KEYS): value}, "body_params": {}}
    else:
        env = {"query_params": {}, "body_params": {random.choice(BODY_KEYS): value}}
    return json.dumps(env, separators=(",", ":"), ensure_ascii=False)


GENERATORS = {"SQLi": gen_sqli, "XSS": gen_xss, "CmdI": gen_cmdi,
              "PathTraversal": gen_pt, "Normal": gen_normal}


def main():
    rows, seen = [], set()
    for label, gen in GENERATORS.items():
        count = attempts = 0
        while count < N_PER_CLASS and attempts < 20000:
            attempts += 1
            raw = gen()
            if raw in HOLDOUT:
                continue
            payload = wrap(encode(raw))
            if payload in seen:
                continue
            seen.add(payload)
            rows.append((payload, label))
            count += 1
        print("%s: %d" % (label, count))
    random.shuffle(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["payload", "label"])
        w.writerows(rows)
    print("wrote", OUT, len(rows), "rows")


if __name__ == "__main__":
    main()
