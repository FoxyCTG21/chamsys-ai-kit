"""Build a SQLite FTS5 index (chunked by heading) from the local Markdown cache."""
from __future__ import annotations

import re
import sqlite3

from .paths import DB_PATH, PAGES_DIR

HEAD_RE = re.compile(r"^(#{1,4})\s+(.*\S)\s*$")


def parse_front_matter(text: str) -> tuple[dict, str]:
    meta: dict[str, str] = {}
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        for line in text[4:end].splitlines():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip().strip('"')
        text = text[end + 5 :]
    return meta, text.strip()


def slug(h: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-")


def chunks(body: str):
    """Yield (heading_path, anchor, text) split at every heading, skipping code fences."""
    stack: list[tuple[int, str]] = []
    state = {"head": "", "anchor": ""}
    buf: list[str] = []
    fence = False

    def flush():
        txt = "\n".join(buf).strip()
        if txt:
            yield state["head"], state["anchor"], txt

    for line in body.splitlines():
        if line.startswith("```"):
            fence = not fence
        m = None if fence else HEAD_RE.match(line)
        if m:
            yield from flush()
            buf.clear()
            level, name = len(m.group(1)), m.group(2)
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, name))
            state["head"] = " > ".join(n for _, n in stack)
            state["anchor"] = slug(name)
        else:
            buf.append(line)
    yield from flush()


def build() -> int:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    DB_PATH.unlink(missing_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.execute(
        "CREATE VIRTUAL TABLE chunks USING fts5("
        "title, heading, body, component UNINDEXED, version UNINDEXED, url UNINDEXED, anchor UNINDEXED,"
        "tokenize='porter unicode61 remove_diacritics 2')"
    )
    n = 0
    for f in sorted(PAGES_DIR.rglob("*.md")):
        meta, body = parse_front_matter(f.read_text(encoding="utf-8"))
        # page file name (e.g. FX_editor, touchosc, multi_console) is a strong topical signal
        slug_words = re.sub(r"[-_]+", " ", f.stem)
        title_idx = f"{meta.get('title', '')} {slug_words}".strip()
        for head, anchor, text in chunks(body):
            db.execute(
                "INSERT INTO chunks VALUES (?,?,?,?,?,?,?)",
                (title_idx, head, text, meta.get("component", ""),
                 meta.get("version", ""), meta.get("url", ""), anchor),
            )
            n += 1
    db.commit()
    db.close()
    return n
