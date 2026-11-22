"""Generate realistic, label-independent Normal rows (same envelope form as dataset_full.csv)."""
import csv
import json
import random
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from api.rules import match_rules  # noqa: E402

random.seed(20261120)

FIRST = ["An", "Binh", "Chi", "Dung", "Hoa", "Khanh", "Lan", "Minh", "Nam", "Phuong",
         "Quang", "Thao", "Trang", "Tuan", "Vy", "Hung", "Linh", "John", "Mary", "Sarah",
         "David", "Emma", "Liam", "Olivia", "Anh", "Duc"]
LAST = ["Nguyen", "Nguyễn", "Tran", "Trần", "Le", "Pham", "Hoang", "Vo", "Dang", "Smith",
        "Johnson", "O'Brien", "D'Angelo", "Brown", "Garcia", "Kim", "Park"]
STREETS = ["Le Loi", "Nguyen Hue", "Hai Ba Trung", "Dien Bien Phu", "Vo Van Tan",
           "Tran Hung Dao", "Pasteur", "Cach Mang Thang 8", "Main St", "Park Ave"]
DISTRICTS = ["District 1", "District 3", "Binh Thanh", "Thu Duc", "Tan Binh", "Go Vap",
             "Hanoi", "Da Nang"]
PRODUCTS = ["iphone 15", "galaxy s24", "macbook air m2", "dell xps 13", "sony wh-1000xm5",
            "logitech mx master 3", "adidas ultraboost", "nike air max 270", "ao polo nam",
            "giay chay bo", "binh giu nhiet 500ml", "may xay sinh to", "tai nghe bluetooth",
            "op lung iphone", "ban phim co", "chuot khong day", "noi chien khong dau",
            "robot hut bui", "kem chong nang", "sach hoc tieng anh", "ba lo laptop",
            "dong ho thong minh", "may anh mirrorless", "quat dieu hoa"]
QUALIFIERS = ["gia re", "under $50", "size M", "mau den", "256gb", "chinh hang", "on sale",
              "free ship", "review", "second hand", "new 2026", "for kids", "bluetooth 5.3"]
NOUNS = ["order", "address", "account", "review", "invoice", "profile", "cart", "wishlist",
         "gift card", "subscription", "delivery slot", "warranty"]
ADJ = ["cash on delivery", "credit card", "bank transfer", "express", "standard", "gift"]
VERBS = ["update", "delete", "cancel", "change", "check", "reset", "confirm"]
SLUGS = ["summer-sale", "new-arrivals", "top-10-laptops", "how-to-pick-a-tent",
         "winter-collection", "gift-guide", "size-chart"]
KEYS = ["id", "q", "search", "name", "item", "page", "file", "username", "cmd"]


def rnd(seq):
    return random.choice(seq)


def person():
    return "%s %s" % (rnd(LAST), rnd(FIRST))


def address():
    return "%d %s, %s" % (random.randint(1, 400), rnd(STREETS), rnd(DISTRICTS))


def product():
    return rnd(PRODUCTS)


def email():
    return "%s.%s%d@%s" % (rnd(FIRST).lower(), rnd(["a", "b", "k", "t"]),
                           random.randint(1, 99), rnd(["gmail.com", "example.com", "outlook.com"]))


def num():
    return random.randint(10, 9999)


TEMPLATES = [
    lambda: person(),
    lambda: address(),
    lambda: "%s %s" % (product(), rnd(QUALIFIERS)),
    lambda: product(),
    lambda: "Can you tell me if %s is in stock?" % product(),
    lambda: "I ordered %s on %02d/%02d but it hasn't arrived yet." % (
        product(), random.randint(1, 28), random.randint(1, 12)),
    lambda: "Please %s my %s - thanks!" % (rnd(VERBS), rnd(NOUNS)),
    lambda: "Is %s better than %s? (need it for work)" % (product(), product()),
    lambda: "Price for %s: %dk VND & free shipping?" % (product(), num()),
    lambda: "Delete my old %s and update the address to %s." % (rnd(NOUNS), address()),
    lambda: "How do I select a %s when the page says 'out of stock'?" % rnd(NOUNS),
    lambda: "Please drop the parcel off at the front desk before 5pm; call me if I'm out.",
    lambda: "Type of %s: %s" % (rnd(NOUNS), rnd(ADJ)),
    lambda: "Order by %s: newest first" % rnd(["date", "price", "rating", "name"]),
    lambda: "Insert a gift note: Happy birthday, %s!" % rnd(FIRST),
    lambda: "Echo %s review: %d/5 stars" % (product(), random.randint(1, 5)),
    lambda: "Tickets: union station -> central park, %d adults" % random.randint(1, 4),
    lambda: "Where can I find a script for %s?" % rnd(["my school play", "a short film", "the podcast"]),
    lambda: "alert me when %s is back in stock (email %s)" % (product(), email()),
    lambda: "ping %s about order #%d" % (rnd(FIRST), num()),
    lambda: "sleep %s for kids age %d-%d" % (rnd(["mask", "sack", "tracker"]), 3, random.randint(5, 12)),
    lambda: "cat and dog toys under %dk" % num(),
    lambda: "id: %d, status: shipped" % num(),
    lambda: "net price: %d,000 VND (incl. 10%% VAT)" % random.randint(10, 999),
    lambda: "SAVE%d" % random.randint(5, 50),
    lambda: "ORD-2026-%05d" % num(),
    lambda: email(),
    lambda: "09%08d" % random.randint(0, 99999999),
    lambda: "https://shop.example.com/p/%s?ref=home" % rnd(SLUGS),
    lambda: "images/products/%s.jpg" % rnd(SLUGS),
    lambda: "blog/2026/%02d/%s.html" % (random.randint(1, 12), rnd(SLUGS)),
    lambda: "price < %dk" % num(),
    lambda: "rated > %d stars and %d%% off" % (random.randint(3, 4), random.randint(5, 70)),
    lambda: "Tom & Jerry, Mickey & Friends",
    lambda: "%s's %s (%s)" % (rnd(FIRST), rnd(NOUNS), rnd(ADJ)),
    lambda: "meeting at %d:%02d on %d/%d" % (random.randint(8, 17), rnd([0, 15, 30, 45]),
                                            random.randint(1, 28), random.randint(1, 12)),
    lambda: "Thanks, great service! Will buy again :)",
    lambda: "xin chao, shop con hang khong? gia bao nhieu a?",
    lambda: "Toi muon doi tra don hang so %d" % num(),
    lambda: "select %s size and colour before checkout" % rnd(["your", "a", "the right"]),
    lambda: "Can I pay by %s or %s?" % (rnd(ADJ), rnd(ADJ)),
]

holdout_values = set()
for name in ("holdout.csv", "holdout2.csv"):
    path = BASE / "data" / "holdout" / name
    if path.exists():
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                data = json.loads(row["payload"])
                for part in (data.get("query_params"), data.get("body_params")):
                    if isinstance(part, dict):
                        holdout_values.update(str(v) for v in part.values())

values, dropped_rule, dropped_holdout = [], 0, 0
seen = set()
tries = 0
while len(values) < 600 and tries < 20000:
    tries += 1
    value = rnd(TEMPLATES)()
    if value in seen:
        continue
    seen.add(value)
    if value in holdout_values:
        dropped_holdout += 1
        continue
    row = json.dumps({"query_params": {rnd(KEYS): value}, "body_params": {}},
                     separators=(",", ":"), ensure_ascii=False)
    if match_rules(row):
        dropped_rule += 1
        continue
    values.append(row)

out = BASE / "data" / "raw" / "dataset_curated_normal.csv"
with open(out, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["payload", "label"])
    for row in values:
        writer.writerow([row, "Normal"])
print("rows=%d dropped_by_rules=%d dropped_as_holdout=%d" % (
    len(values), dropped_rule, dropped_holdout))
