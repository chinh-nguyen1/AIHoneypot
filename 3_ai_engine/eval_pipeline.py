"""Evaluate the full local path (rules + ML) on a labelled CSV (payload,label)."""
import collections
import csv
import os
import sys

sys.path.insert(0, os.getcwd())

from api import main  # noqa: E402
from api.rules import match_rules  # noqa: E402

ATTACKS = ("SQLi", "XSS", "CmdI", "PathTraversal")
rows = []
for path in sys.argv[1:]:
    with open(path, newline="", encoding="utf-8") as f:
        rows.extend(csv.DictReader(f))

print("model release:", main.AI_MODEL_RELEASE, "| candidate:", main.AI_MODEL_CANDIDATE)
if main.model is None:
    print("WARNING: ML model not loaded; only the rules are being measured")

stats = {label: collections.Counter() for label in ("Normal",) + ATTACKS}
bad = collections.defaultdict(list)
for row in rows:
    label, payload = row["label"], row["payload"]
    via = "rule" if match_rules(payload) else "ml"
    result = main._predict_local(payload)
    if result["classification_status"] != "CLASSIFIED":
        outcome = "needs_review"
    elif result["attack_type"] == label:
        outcome = "correct"
    elif label == "Normal":
        outcome = "normal_as_attack"
    elif result["attack_type"] == "Normal":
        outcome = "attack_as_normal"
    else:
        outcome = "wrong_attack_type"
    stats[label][outcome] += 1
    stats[label]["via_" + via] += 1
    if outcome not in ("correct", "needs_review") or (
        outcome == "needs_review" and label != "Normal"
    ):
        if len(bad[label]) < 12:
            conf = result["confidence"]
            bad[label].append(
                "%-17s %-13s conf=%s %s"
                % (outcome, result["attack_type"], conf if conf is None else round(conf, 2),
                   payload[:90])
            )

print("%-14s %5s %8s %8s %8s %8s %8s" % (
    "label", "n", "correct", "review", "as_norm", "as_atk", "wrongtyp"))
for label, c in stats.items():
    n = sum(c[k] for k in ("correct", "needs_review", "attack_as_normal",
                           "normal_as_attack", "wrong_attack_type"))
    if n:
        print("%-14s %5d %8d %8d %8d %8d %8d   (rule %d / ml %d)" % (
            label, n, c["correct"], c["needs_review"], c["attack_as_normal"],
            c["normal_as_attack"], c["wrong_attack_type"], c["via_rule"], c["via_ml"]))

atk_n = sum(sum(stats[a][k] for k in ("correct", "needs_review", "attack_as_normal",
                                      "wrong_attack_type")) for a in ATTACKS)
atk_as_normal = sum(stats[a]["attack_as_normal"] for a in ATTACKS)
nor_n = sum(stats["Normal"][k] for k in ("correct", "needs_review", "normal_as_attack"))
nor_fp = stats["Normal"]["normal_as_attack"]


def pct(a, b):
    return 100.0 * a / b if b else 0.0


print()
print("Criteria for enabling the Gemini hybrid:")
v = pct(atk_as_normal, atk_n)
print("  1. attack read as Normal  %.1f%%  (< 1%%)  %s" % (v, "PASS" if v < 1 else "FAIL"))
v = pct(nor_fp, nor_n)
print("  2. Normal read as attack  %.1f%%  (< 2%%)  %s" % (v, "PASS" if v < 2 else "FAIL"))
for a in ATTACKS:
    n = sum(stats[a][k] for k in ("correct", "needs_review", "attack_as_normal",
                                  "wrong_attack_type"))
    v = pct(stats[a]["correct"], n)
    print("  3. %-13s classified correctly %.1f%%  (>= 90%%)  %s" % (
        a, v, "PASS" if v >= 90 else "FAIL"))

print()
print("== problem cases (wrong, or attack left as NEEDS_REVIEW)")
for label, items in bad.items():
    print(label)
    for s in items:
        print("   ", s)
