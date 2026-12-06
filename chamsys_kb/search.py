from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass

from .crawl import page_file
from .index import parse_front_matter
from .paths import DB_PATH

STOP = set("a an the of to in on for and or is are how do does can i my with what which when where why it this that be as at by from create make use using set add want need get new".split())


@dataclass
class Hit:
    title: str
    heading: str
    component: str
    version: str
    url: str
    snippet: str
    score: float


def _connect() -> sqlite3.Connection:
    if not DB_PATH.exists():
        raise SystemExit("No index found. Run: python -m chamsys_kb sync   (downloads docs and builds the index)")
    return sqlite3.connect(DB_PATH)


def _fts_query(q: str, mode: str) -> str:
    words = re.findall(r"[\w\-\.]+", q.lower())
    toks = [t for t in words if t not in STOP] or re.findall(r"\w+", q.lower())
    toks = ['"%s"' % t.replace('"', "") for t in toks]
    return (" AND " if mode == "and" else " OR ").join(toks)


def search(query: str, component: str | None = None, version: str | None = None, limit: int = 6) -> list[Hit]:
    db = _connect()
    where, params = "", []
    if component:
        where += " AND component = ?"
        params.append(component)
    if version:
        where += " AND version = ?"
        params.append(version)
    def vkey(v: str):
        return tuple(int(x) if x.isdigit() else 0 for x in v.split("."))

    hits, seen = [], set()
    # strict (all words) matches first, then looser (any word) to fill up to `limit`
    for mode in ("and", "or"):
        rows = db.execute(
            "SELECT title, heading, component, version, url, anchor, "
            "snippet(chunks, 2, '[', ']', ' ... ', 40), bm25(chunks, 6.0, 4.0, 1.0) AS s "
            f"FROM chunks WHERE chunks MATCH ?{where} ORDER BY s LIMIT ?",
            [_fts_query(query, mode), *params, limit * 8],
        ).fetchall()
        # same section in several versions: keep the newest unless a version was requested
        rows.sort(key=lambda r: (round(r[7], 4), tuple(-n for n in vkey(r[3]))))
        for title, heading, comp, ver, url, anchor, snip, s in rows:
            full = f"{url}#{anchor}" if anchor else url
            ident = (comp, title, heading) if not version else full
            if ident in seen:
                continue
            seen.add(ident)
            hits.append(Hit(title, heading, comp, ver, full, snip.replace(chr(10), " "), s))
            if len(hits) == limit:
                return hits
    return hits


def get_page(ref: str, max_chars: int = 20000) -> str:
    """ref = official URL (optionally with #anchor) or 'component/version/path'."""
    url = ref.split("#")[0]
    if not url.startswith("http"):
        url = "https://docs.chamsys.co.uk/" + url.strip("/").removesuffix(".html") + ".html"
    f = page_file(url)
    if not f.exists():
        raise FileNotFoundError(f"Page not in local cache: {url}")
    meta, body = parse_front_matter(f.read_text(encoding="utf-8"))
    out = f"# {meta.get('title', '')}\nSource: {meta.get('url', '')}\n\n{body}"
    if len(out) > max_chars:
        out = out[:max_chars] + "\n\n[truncated: use search to find the exact section]"
    return out


def products() -> list[tuple[str, str, int]]:
    db = _connect()
    return db.execute(
        "SELECT component, version, COUNT(DISTINCT url) FROM chunks GROUP BY component, version ORDER BY 1, 2"
    ).fetchall()
