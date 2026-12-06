from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Local data (downloaded pages + index) lives outside version control.
DATA_DIR = Path(os.environ.get("CHAMSYS_KB_DATA", ROOT / "data"))
PAGES_DIR = DATA_DIR / "pages"
DB_PATH = DATA_DIR / "index.sqlite"
CATALOG_PATH = ROOT / "catalog" / "pages.tsv"

BASE = "https://docs.chamsys.co.uk"
USER_AGENT = (
    "chamsys-ai-kit/0.1 (personal local index for reference use; "
    "https://github.com/FoxyCTG21/chamsys-ai-kit)"
)
