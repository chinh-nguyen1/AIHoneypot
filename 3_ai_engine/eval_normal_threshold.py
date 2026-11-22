"""Sweep a Normal-specific acceptance threshold on ML-only predictions."""
import csv
import os
import sys

sys.path.insert(0, os.getcwd())

from api import main  # noqa: E402
from api.rules import match_rules  # noqa: E402

print("model release:", main.AI_MODEL_RELEASE, "| candidate:", main.AI_MODEL_CANDIDATE)
if main.model is None:
    raise SystemExit("ML model is not loaded")

rows = []
for path in sys.argv[1:]:
    with open(path, newline="", encoding="utf-8") as f:
        rows.extend(csv.DictReader(f))

classes = [str(c) for c in main.model.classes_]
normal, attacks, weak = [], [], []
for row in rows:
    proba = main.model.predict_proba(main.vectorizer.transform([row["payload"]]))[0]
    best = max(range(len(classes)), key=lambda i: proba[i])
    item = (classes[best], float(proba[best]), match_rules(row["payload"]) is None)
    (normal if row["label"] == "Normal" else attacks).append(item)
    if row["label"] == "Normal" and (item[0] != "Normal" or item[1] < 0.6):
        weak.append((item[0], round(item[1], 2), row["payload"][:100]))

unmatched = [a for a in attacks if a[2]]
print("Normal rows: %d | attack rows: %d (rule-missed: %d)" % (
    len(normal), len(attacks), len(unmatched)))
print()
print("%-6s %-22s %-26s %-26s" % (
    "th", "Normal accepted", "attacks read as Normal", "...of rule-missed only"))
th = 0.40
while th <= 0.851:
    acc = sum(1 for c, p, _ in normal if c == "Normal" and p >= th)
    bad_all = sum(1 for c, p, _ in attacks if c == "Normal" and p >= th)
    bad_miss = sum(1 for c, p, _ in unmatched if c == "Normal" and p >= th)
    print("%-6.2f %3d/%-3d (%5.1f%%)      %3d/%-3d (%5.1f%%)         %3d/%-3d (%5.1f%%)" % (
        th, acc, len(normal), 100.0 * acc / max(len(normal), 1),
        bad_all, len(attacks), 100.0 * bad_all / max(len(attacks), 1),
        bad_miss, len(unmatched), 100.0 * bad_miss / max(len(unmatched), 1)))
    th += 0.05

print()
ps = sorted(p for c, p, _ in normal if c == "Normal")
print("Normal predicted as Normal: %d/%d" % (len(ps), len(normal)))
if ps:
    print("  p(Normal) min/median/max: %.2f / %.2f / %.2f" % (ps[0], ps[len(ps) // 2], ps[-1]))
wrong = [(c, round(p, 2)) for c, p, _ in normal if c != "Normal"]
print("Normal rows predicted as an attack class (first 10):", wrong[:10])

print()
print("Normal rows the model doubts (predicted class, p, payload):")
for entry in sorted(weak, key=lambda e: e[1])[:15]:
    print("   ", entry)
