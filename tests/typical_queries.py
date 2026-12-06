"""Smoke test: typical questions must surface the expected docs page in the top results.

Run: python tests/typical_queries.py   (needs the index: python -m chamsys_kb sync)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from chamsys_kb import search  # noqa: E402

# (query, component filter, substring expected in one of the top-5 URLs)
CASES = [
    ("how to patch a fixture", "magicq", "patch"),
    ("record a palette", "magicq", "palette"),
    ("create a chase cue stack", "magicq", "cue_stack"),
    ("busking with playbacks", "magicq", "busking"),
    ("open sound control OSC commands", "magicq", "osc"),
    ("Art-Net output universe settings", "magicq", "output"),
    ("sACN output", "magicq", "output"),
    ("MIDI input trigger", "magicq", "midi"),
    ("timecode SMPTE cue stack", "magicq", "timecode"),
    ("create a macro", "magicq", "macro"),
    ("effects FX engine", "magicq", "fx_"),
    ("remote control ethernet protocol", "magicq", "remote"),
    ("QuickQ patching fixtures", "quickq", "patch"),
    ("GeNetix node DMX ports", "genetix", "genetix"),
    ("MediaMaster media server layers", "mediamaster", "mediamaster"),
    ("what changed in the latest MagicQ release", "magicq-change-notes", "change"),
    ("10Scene gateway setup", None, "10scene"),
    ("install MagicQ software drivers", "magicq", "install"),
]

fails = 0
for q, comp, expect in CASES:
    hits = search.search(q, comp, limit=5)
    ok = any(expect in h.url.lower() for h in hits)
    fails += not ok
    top = hits[0].url.replace("https://docs.chamsys.co.uk/", "") if hits else "-"
    print(f"{'PASS' if ok else 'FAIL'}  {q!r:52} -> {top}")
print(f"\n{len(CASES) - fails}/{len(CASES)} passed")
sys.exit(1 if fails else 0)
