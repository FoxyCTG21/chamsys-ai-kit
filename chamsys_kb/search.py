from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass

from .crawl import page_file
from .index import parse_front_matter
from .paths import DB_PATH
from .query import analyze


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


def _known(db: sqlite3.Connection, tok: str) -> bool:
    """True if the token matches anything in the index (drops leftover non-English words)."""
    try:
        return db.execute("SELECT 1 FROM chunks WHERE chunks MATCH ? LIMIT 1", ['"%s"' % tok]).fetchone() is not None
    except sqlite3.Error:
        return False


def _fts_query(tokens: list[str], mode: str) -> str:
    toks = ['"%s"' % t.replace('"', "") for t in tokens]
    return (" AND " if mode == "and" else " OR ").join(toks)


def _vkey(v: str):
    return tuple(int(x) if x.isdigit() else 0 for x in v.split("."))


NOISE_URL = ("weee", "archive", "warranty", "fccp15", "edition-notes", "safetynotes")


PREFERRED = ("magicq", "quickq")


def _browse(db, component, url_like, limit):
    """No topical words (e.g. 'MediaMaster release notes'): list the newest pages of the component."""
    sql, params = "SELECT DISTINCT url, title, component, version FROM chunks WHERE component = ?", [component]
    if url_like:
        sql += " AND url LIKE ?"
        params.append(url_like)
    rows = sorted(db.execute(sql, params).fetchall(), reverse=True)
    return [Hit(t, "", c, v, u, "", 0.0) for u, t, c, v in rows[:limit]]


def _run(db, tokens, component, version, url_like, limit, change_intent):
    where, params = "", []
    if component:
        where += " AND component = ?"
        params.append(component)
    if version:
        where += " AND version = ?"
        params.append(version)
    if url_like:
        where += " AND url LIKE ?"
        params.append(url_like)
    hits, seen = [], set()
    sel = (
        "SELECT title, heading, component, version, url, anchor, "
        "snippet(chunks, 2, '[', ']', ' ... ', 40), bm25(chunks, 6.0, 4.0, 1.0) AS s, rowid "
        f"FROM chunks WHERE chunks MATCH ?{where} ORDER BY s LIMIT ?"
    )
    # any-word matches, with a bonus for chunks that contain every word
    rows = db.execute(sel, [_fts_query(tokens, "or"), *params, limit * 30]).fetchall()
    strict = {r[8] for r in db.execute(sel, [_fts_query(tokens, "and"), *params, limit * 30]).fetchall()}
    scored = []
    for r in rows:
        sc = r[7]
        if r[8] in strict:
            sc *= 1.3
        # several query words in the page name/title => the page is about this topic
        tw = [w for w in re.findall(r"\w+", r[0].lower()) if len(w) >= 2]
        m = sum(1 for t in tokens if any(w.startswith(t[:5]) or t.startswith(w[:5]) for w in tw))
        if m >= 2:
            sc *= 1 + 0.3 * (m - 1)
        # release notes and boilerplate pages are rarely what a how-to question wants
        if (r[2].endswith("change-notes") and not change_intent) or any(n in r[4] for n in NOISE_URL):
            sc *= 0.5
        if not component and r[2] in PREFERRED:
            sc *= 1.25  # no product named: the two main product lines win ties
        scored.append((round(sc, 4), tuple(-n for n in _vkey(r[3])), r))
    scored.sort(key=lambda x: (x[0], x[1]))
    for sc, _, (title, heading, comp, ver, url, anchor, snip, _s, _id) in scored:
        full = f"{url}#{anchor}" if anchor else url
        ident = (comp, title, heading) if not version else full
        if ident in seen:
            continue
        seen.add(ident)
        hits.append(Hit(title, heading, comp, ver, full, snip.replace(chr(10), " "), sc))
        if len(hits) == limit:
            break
    return hits


def search(query: str, component: str | None = None, version: str | None = None, limit: int = 6) -> list[Hit]:
    db = _connect()
    a = analyze(query, component)
    tokens = [t for t in a.tokens if _known(db, t)] or a.tokens
    if not tokens and a.component:
        return _browse(db, a.component, a.url_like, limit)
    hits = _run(db, tokens, a.component, version, a.url_like, limit, a.change_intent)
    if not hits and a.url_like:  # version page not found: relax the version filter
        hits = _run(db, tokens, a.component, version, None, limit, a.change_intent)
    if not hits and a.component and a.component != component:  # inferred filter too strict
        hits = _run(db, tokens, component, version, None, limit, a.change_intent)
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
