"""Generate llms.txt (links + titles only) from catalog/pages.tsv. Run after a sync."""
import csv
from collections import defaultdict
from pathlib import Path

root = Path(__file__).resolve().parent.parent
groups = defaultdict(list)
with open(root / "catalog" / "pages.tsv", encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        groups[(r["component"], r["version"])].append((r["title"], r["url"]))

lines = [
    "# ChamSys documentation index",
    "",
    "> Index of titles and official URLs of https://docs.chamsys.co.uk (MagicQ, QuickQ, MediaMaster, GeNetix, MagicVis...).",
    "> Content is (c) ChamSys Ltd; read it at the official links. Unofficial index, see NOTICE.md.",
    "",
]
for (comp, ver), pages in sorted(groups.items()):
    lines.append(f"## {comp} {ver}".rstrip())
    lines += [f"- [{t or u}]({u})" for t, u in pages]
    lines.append("")
(root / "llms.txt").write_text("\n".join(lines), encoding="utf-8", newline="\n")
print("llms.txt:", sum(len(p) for p in groups.values()), "links")
