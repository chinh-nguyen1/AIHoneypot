"""Convert training CSVs to the PHP log form (empty {} -> []) used in production."""
import csv
import json
from pathlib import Path

RAW = Path(__file__).resolve().parent / "data" / "raw"
OUT = RAW / "php_form"
SOURCES = ["dataset_full.csv", "dataset_curated.csv", "dataset_curated_extra.csv"]


def to_php(payload):
    d = json.loads(payload)
    for k in ("query_params", "body_params"):
        if d.get(k) == {}:
            d[k] = []
    return json.dumps(d, separators=(",", ":"), ensure_ascii=False)


OUT.mkdir(exist_ok=True)
for name in SOURCES:
    n = 0
    dst = OUT / name.replace(".csv", "_php.csv")
    with open(RAW / name, newline="", encoding="utf-8") as fi, \
            open(dst, "w", newline="", encoding="utf-8") as fo:
        w = csv.writer(fo)
        w.writerow(["payload", "label"])
        for row in csv.DictReader(fi):
            w.writerow([to_php(row["payload"]), row["label"]])
            n += 1
    print(name, "->", dst.name, n, "rows")
