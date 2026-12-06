# AGENTS.md

Instructions for AI coding/assistant agents (Codex, Cursor, Copilot, Claude Code, Gemini CLI, etc.) working in or with this repository.

## What this repo is
Tooling to build and query a **local** search index of the official ChamSys docs (https://docs.chamsys.co.uk), plus skills, agents and prompts that use it. The docs themselves are (c) ChamSys Ltd and are **not** included in this repo.

## Commands
```
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt   # Linux/macOS: .venv/bin/pip
python -m chamsys_kb sync                      # polite crawl + build index (data/ is git-ignored)
python -m chamsys_kb search "cue stack tracking" -c magicq
python -m chamsys_kb get magicq/1.9.9.x/manual/busking
python -m chamsys_kb serve                     # MCP server over stdio
```

## Answering ChamSys questions
Follow `prompts/system-prompt.md`: look up in the index, answer in the user's language, keep UI labels in English, cite official URLs, never invent menus/settings.

## Rules for contributors/agents
- Never commit `data/` or any copy of the manuals. `catalog/pages.tsv` and `llms.txt` (titles + URLs only) are the only content-derived files allowed.
- Keep crawl delay >= 0.5 s and the identifying User-Agent. Respect robots.txt content signals (`ai-train=no`).
- Do not use downloaded docs to train or fine-tune any model.
