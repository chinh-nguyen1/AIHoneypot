"""Measure the signature rules on labelled CSV files (no model involved)."""
import collections
import csv
import sys

from api.rules import match_rules

LABELS = ["Normal", "SQLi", "XSS", "CmdI", "PathTraversal"]
table = {label: collections.Counter() for label in LABELS}
examples = collections.defaultdict(list)
misses = collections.defaultdict(list)

for path in sys.argv[1:]:
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            label = row["label"]
            hit = match_rules(row["payload"])
            got = hit.attack_type if hit else "no_match"
            table[label][got] += 1
            if not hit and label != "Normal" and len(misses[label]) < 8:
                misses[label].append(row["payload"][:120])
            if hit and hit.attack_type != label:
                key = (label, hit.attack_type, hit.rule_id)
                if len(examples[key]) < 2:
                    examples[key].append(row["payload"][:120])

for label in LABELS:
    total = sum(table[label].values())
    if total == 0:
        continue
    print("== %s (n=%d)" % (label, total))
    for got, n in table[label].most_common():
        print("   %-14s %5d  (%.1f%%)" % (got, n, 100.0 * n / total))
print()
print("== mismatches: true label -> rule hit [rule id]")
for (label, got, rule), items in sorted(examples.items()):
    print("%s -> %s [%s]" % (label, got, rule))
    for s in items:
        print("     ", s)

print()
print("== no_match samples (attacks the rules miss)")
for label, items in misses.items():
    print(label)
    for s in items:
        print("     ", s)
