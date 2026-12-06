---
name: chamsys-docs
description: Answer questions about ChamSys products (MagicQ consoles/PC software, QuickQ, MediaMaster, GeNetix, MagicVis, MagicHD, 10Scene, TouchScene, SnakeSys) by searching the official ChamSys documentation index instead of answering from memory. Use whenever the user asks how to do something in MagicQ or QuickQ (patching, playbacks, cue stacks, palettes, effects, macros, DMX/Art-Net/sACN, OSC, MIDI, timecode, remote, media), about console or software settings, version differences or change notes, or mentions ChamSys. Triggers in Spanish too - "MagicQ", "consola ChamSys", "cómo hago X en MagicQ".
---

# ChamSys docs lookup

Never answer ChamSys questions from memory alone: menus, button names and defaults change between versions. Look them up, then answer and cite.

## Workflow

1. **Identify product and version.** If the user did not say, ask once (MagicQ vs QuickQ, and software version if it matters). Default to the newest version in the index and say so.
2. **Search.** Use whichever is available, in this order:
   - MCP tools `chamsys_search` / `chamsys_get_page` (server `chamsys-docs`).
   - CLI from the repo root: `python -m chamsys_kb search "<query>" -c magicq -n 6` and `python -m chamsys_kb get <url-or-ref>`.
   - If neither index exists, run `python -m chamsys_kb sync` (needs a few minutes, one-time) or fall back to the official site `https://docs.chamsys.co.uk` and `catalog/pages.tsv` for the right URL.
3. **Query preferably in English** (the docs are English; the search tool also understands basic Spanish and product names, but English terms are most reliable). Use the vocabulary of the docs: "cue stack", "playback", "palette", "fixture schedule", "Patch window", "Setup window". Try 2-3 phrasings if the first returns nothing; filter with `-c` when the product is known.
4. **Open the best page** with `get` before giving procedures. Search snippets are not enough for step-by-step instructions.
5. **Answer in the user's language** (usually Spanish), keep exact UI labels in English as they appear on the console, and give numbered steps.
6. **Cite**: end with the official URL(s) you used. State the product/version they apply to.

## Rules

- If the docs do not cover it, say so. Do not invent buttons, menu paths, OSC addresses or settings.
- Distinguish console hardware (MQ50, MQ70, MQ80, MQ100, MQ500, MQ500M, Stadium...) from PC/Mac software where the docs do.
- Quote the docs sparingly; paraphrase. Do not paste whole pages.
- The docs are (c) ChamSys Ltd. Index is for reference use; never redistribute it or use it to train models.
