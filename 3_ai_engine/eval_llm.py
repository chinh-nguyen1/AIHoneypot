"""Measure Gemini escalation on payloads that the rules miss and the gate lets through.

Sends at most --max SYNTHETIC test payloads to the Gemini API, paced at --rpm requests per minute.
"""
import argparse
import csv
import logging
import os
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, os.getcwd())

from api import llm_escalation as llm  # noqa: E402
from api.gate import should_escalate  # noqa: E402
from api.rules import match_rules  # noqa: E402

logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")

parser = argparse.ArgumentParser()
parser.add_argument("files", nargs="+")
parser.add_argument("--rpm", type=float, default=5.0)
parser.add_argument("--max", type=int, default=40)
args = parser.parse_args()

if not llm.is_enabled():
    raise SystemExit(
        "Escalation is not enabled: put GEMINI_API_KEY and GEMINI_MODEL in .env, "
        "recreate ai_engine and pass -e AI_LLM_ESCALATION=1"
    )

rows = []
for path in args.files:
    with open(path, newline="", encoding="utf-8") as f:
        rows.extend(csv.DictReader(f))

seen = set()
attacks, normals = [], []
for row in rows:
    payload, label = row["payload"], row["label"]
    if payload in seen:
        continue
    seen.add(payload)
    if match_rules(payload) is not None or not should_escalate(payload):
        continue
    (normals if label == "Normal" else attacks).append((label, payload))


def round_robin(items):
    groups = defaultdict(list)
    for item in items:
        groups[item[0]].append(item)
    out = []
    while any(groups.values()):
        for label in list(groups):
            if groups[label]:
                out.append(groups[label].pop(0))
    return out


take_attacks = min(len(attacks), int(args.max * 0.7))
take_normals = min(len(normals), args.max - take_attacks)
selected = round_robin(attacks)[:take_attacks] + normals[:take_normals]
print("model:", os.getenv("GEMINI_MODEL"), "| payloads:", len(selected),
      "| pace: %.1f requests/minute" % args.rpm)

results = defaultdict(Counter)
problems = []
delay = 60.0 / max(args.rpm, 0.1)
for index, (label, payload) in enumerate(selected):
    ok, verdict = llm._request_verdict(payload[: llm.MAX_PAYLOAD_CHARS])
    if not ok:
        outcome = "api_failure"
    elif verdict is None:
        outcome = "no_upgrade"
    elif verdict[0] == label:
        outcome = "correct"
    elif label == "Normal":
        outcome = "false_upgrade"
    else:
        outcome = "wrong_type"
    results[label][outcome] += 1
    bad = outcome in ("wrong_type", "false_upgrade", "api_failure") or (
        label != "Normal" and outcome == "no_upgrade")
    if bad:
        problems.append((label, outcome, verdict, payload[:100]))
    if index < len(selected) - 1:
        time.sleep(delay)

print()
print("%-14s %3s %8s %8s %10s %8s %6s" % (
    "label", "n", "correct", "wrongtyp", "no_upgrade", "falseup", "apifail"))
for label, c in results.items():
    n = sum(c.values())
    print("%-14s %3d %8d %8d %10d %8d %6d" % (
        label, n, c["correct"], c["wrong_type"], c["no_upgrade"],
        c["false_upgrade"], c["api_failure"]))

att = [c for lab, c in results.items() if lab != "Normal"]
att_n = sum(sum(c.values()) for c in att)
att_ok = sum(c["correct"] for c in att)
nor = results.get("Normal", Counter())
nor_n = sum(nor.values())
fails = sum(c["api_failure"] for c in results.values())
print()
print("Attacks upgraded to the correct type: %d/%d" % (att_ok, att_n))
print("Attacks upgraded to a wrong type:     %d" % sum(c["wrong_type"] for c in att))
print("Normal rows wrongly upgraded:         %d/%d" % (nor["false_upgrade"], nor_n))
print("API failures:                         %d/%d" % (fails, len(selected)))
print()
print("== problems (label, outcome, verdict, payload)")
for entry in problems[:25]:
    print("   ", entry)
