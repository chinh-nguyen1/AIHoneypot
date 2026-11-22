"""Measure cheap pre-filters that decide which NEEDS_REVIEW payloads are worth a Gemini call."""
import csv
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from api.rules import match_rules  # noqa: E402


def values(payload):
    try:
        data = json.loads(payload)
    except (TypeError, ValueError):
        return [payload]
    out = []

    def walk(obj):
        if isinstance(obj, str):
            out.append(obj)
        elif isinstance(obj, dict):
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    walk(data)
    return out


def rx(*patterns):
    return [re.compile(p, re.IGNORECASE) for p in patterns]


CHARS = rx(
    r"(?<![A-Za-z])'|'(?![A-Za-z])", r'["`]', r"[<>]", r";|&&|\|\||\||\$[\(\{A-Za-z_]",
    r"%[0-9a-f]{2}", r"\.\.", r"\\", r"[{}]", r"--|/\*",
)
PATH = rx(
    r"/(?:etc|bin|usr|proc|var|root|home|tmp)/",
    r"\b[a-z]:[/\\]",
    r"\.(?:ini|conf|cnf|passwd|htaccess|env|git)\b",
    r"^\s*[\w./-]+\.(?:php|asp|aspx|jsp|xml|inc)\s*$",
)
SQLCTX = rx(
    r"\b(?:or|and|xor)\s+(?:\(|\d+\s*(?:[=<>]|between\b|like\b|in\b)|\d+\b"
    r"|true\b|false\b|not\b|null\b)",
    r"\b(?:having|waitfor\s+delay|benchmark\s*\(|sleep\s*\()",
)
CMDWORD = rx(
    r"^\s*(?:ls|cat|id|whoami|uname|ps|env|w|who|uptime|df|pwd|ifconfig|ipconfig"
    r"|netstat|dir)\b(?:\s+(?:-\w+|/[\w./-]*))*\s*$",
)
GATES = [
    ("G1 odd characters", CHARS),
    ("G2 + system paths", CHARS + PATH),
    ("G3 + SQL boolean syntax", CHARS + PATH + SQLCTX),
    ("G4 + bare shell commands", CHARS + PATH + SQLCTX + CMDWORD),
]


def sent(patterns, payload):
    return any(p.search(v) for v in values(payload) for p in patterns)


def load(path):
    p = Path(path)
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return [(r["payload"], r["label"]) for r in csv.DictReader(f)]


hold = []
for name in ("holdout.csv", "holdout2.csv", "holdout3.csv"):
    hold += load(BASE / "data" / "holdout" / name)
hold3 = load(BASE / "data" / "holdout" / "holdout3.csv")
templates = load(BASE / "data" / "raw" / "dataset_curated_normal.csv")
raw = load(BASE / "data" / "raw" / "dataset_full.csv")

sets = {
    "Normal (holdouts)": [p for p, l in hold if l == "Normal"],
    "Normal (templates)": [p for p, l in templates if l == "Normal"],
    "rule-missed attacks (holdouts)": [
        p for p, l in hold if l != "Normal" and match_rules(p) is None],
    "rule-missed attacks (holdout3 hard)": [
        p for p, l in hold3 if l != "Normal" and match_rules(p) is None],
    "rule-missed attacks (dataset_full)": [
        p for p, l in raw if l != "Normal" and match_rules(p) is None],
}

print("Share of each group that would be SENT to Gemini:")
print("  (Normal: lower is better | rule-missed attacks: higher is better)")
print()
header = "%-26s" % "gate" + "".join("%-22s" % k.split(" (")[0] + "" for k in [])
names = list(sets)
print("%-26s" % "group (n)" + "".join("%-26s" % ("%s (%d)" % (n, len(sets[n]))) for n in names)[:0])
for name in names:
    print("  %-40s n=%d" % (name, len(sets[name])))
print()
print("%-26s" % "gate" + "".join("%-9s" % ("g%d" % (i + 1)) for i in range(len(names))))
print("%-26s" % "" + "  ".join("g%d=%s" % (i + 1, n[:24]) for i, n in enumerate(names)))
for gname, pats in GATES:
    cells = []
    for n in names:
        items = sets[n]
        pct = 100.0 * sum(1 for p in items if sent(pats, p)) / max(len(items), 1)
        cells.append("%-9s" % ("%.0f%%" % pct))
    print("%-26s" % gname + "".join(cells))

best = GATES[-1][1]
print()
print("== G4: rule-missed attacks in holdouts NOT sent to Gemini (stay unclassified)")
for p in sets["rule-missed attacks (holdouts)"]:
    if not sent(best, p):
        print("   ", p[:110])
print()
print("== G4: Normal holdout rows that WOULD be sent (first 15)")
n = 0
for p in sets["Normal (holdouts)"]:
    if sent(best, p) and n < 15:
        print("   ", p[:110])
        n += 1
