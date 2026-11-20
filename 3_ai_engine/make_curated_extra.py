"""Extra CmdI rows that read system files, so '; cat /etc/passwd' is not read as PathTraversal."""
import csv
import random
from pathlib import Path

import make_curated_dataset as base

random.seed(77)
OUT = Path(__file__).resolve().parent / "data" / "raw" / "dataset_curated_extra.csv"
READERS = ["cat", "head", "tail", "more", "less", "head -n 5", "tail -n 5", "nl", "tac"]
FILES = ["/etc/passwd", "/etc/hosts", "/etc/hostname", "/etc/shadow", "/etc/issue",
         "/etc/os-release", "/proc/version", "/var/log/auth.log"]
PREFIX = ["", "1", "127.0.0.1", "test", "example.com", "8.8.8.8", "file.txt"]
SEP = [";", "|", "&&", "||", "&", "\n"]
N = 300

rows, seen, attempts = [], set(), 0
while len(rows) < N and attempts < 20000:
    attempts += 1
    cmd = random.choice(READERS) + " " + random.choice(FILES)
    pre = random.choice(PREFIX)
    r = random.random()
    if r < 0.12:
        raw = pre + "$(" + cmd + ")"
    elif r < 0.22:
        raw = pre + "`" + cmd + "`"
    else:
        raw = pre + random.choice(SEP) + random.choice(["", " "]) + cmd
    if raw in base.HOLDOUT:
        continue
    payload = base.wrap(base.encode(raw))
    if payload in seen:
        continue
    seen.add(payload)
    rows.append((payload, "CmdI"))

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["payload", "label"])
    w.writerows(rows)
print("wrote", OUT, len(rows), "rows")
