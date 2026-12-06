"""Question carousel: runs the question bank in rounds and reports pass rate per category.

A question passes if one of the expected substrings appears in the URL of any of the top-K hits.

  python tests/carousel.py                 # all questions, rounds of 10
  python tests/carousel.py --cat quickq    # one category
  python tests/carousel.py --top 3         # stricter: only top 3 hits
  python tests/carousel.py -q              # only failures + summary
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from chamsys_kb import search  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--cat")
ap.add_argument("--top", type=int, default=5)
ap.add_argument("--round", type=int, default=10)
ap.add_argument("-q", "--quiet", action="store_true")
a = ap.parse_args()
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

qs = json.loads((Path(__file__).parent / "questions.json").read_text(encoding="utf-8"))
if a.cat:
    qs = [q for q in qs if q["cat"] == a.cat]

stats = defaultdict(lambda: [0, 0])
fails = []
for i, item in enumerate(qs):
    if i % a.round == 0 and not a.quiet:
        print(f"\n--- Ronda {i // a.round + 1} ---")
    hits = search.search(item["q"], item.get("component"), limit=a.top)
    ok = any(e.lower() in h.url.lower() for h in hits for e in item["expect"])
    stats[item["cat"]][0] += ok
    stats[item["cat"]][1] += 1
    if not ok:
        fails.append((item, hits))
    if not a.quiet or not ok:
        top = hits[0].url.replace("https://docs.chamsys.co.uk/", "") if hits else "-"
        print(f"{'PASS' if ok else 'FAIL'}  {item['q'][:52]:52} -> {top}")

print("\n=== Resumen ===")
tp = tt = 0
for cat, (p, t) in stats.items():
    print(f"{cat:12} {p}/{t}")
    tp, tt = tp + p, tt + t
print(f"{'TOTAL':12} {tp}/{tt}  ({100 * tp // max(tt, 1)}%)")
sys.exit(0 if tp == tt else 1)
