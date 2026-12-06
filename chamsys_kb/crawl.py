"""Polite crawler: sitemap -> Markdown files in data/pages (never committed)."""
from __future__ import annotations

import argparse
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup
from markdownify import markdownify as md

from .paths import BASE, CATALOG_PATH, PAGES_DIR, USER_AGENT

NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
VERSION_RE = re.compile(r"^\d+(\.\d+)*(\.x)?$|^latest$|^next$")


def fetch(url: str, retries: int = 3) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(2 * (attempt + 1))
    raise RuntimeError("unreachable")


def sitemap_urls() -> list[str]:
    index = ET.fromstring(fetch(f"{BASE}/sitemap.xml"))
    urls: list[str] = []
    for loc in index.findall("s:sitemap/s:loc", NS):
        sm = ET.fromstring(fetch(loc.text.strip()))
        urls += [u.text.strip() for u in sm.findall("s:url/s:loc", NS)]
        time.sleep(0.3)
    return sorted(set(urls))


def split_url(url: str) -> tuple[str, str, str]:
    """Return (component, version, page-path) from a docs URL."""
    parts = [p for p in urlparse(url).path.split("/") if p]
    component = parts[0]
    rest = parts[1:]
    version = ""
    if rest and VERSION_RE.match(rest[0]):
        version, rest = rest[0], rest[1:]
    return component, version, "/".join(rest)


def page_file(url: str):
    component, version, rest = split_url(url)
    name = rest.removesuffix(".html") + ".md"
    return PAGES_DIR / component / (version or "_") / name


def html_to_markdown(html: bytes, url: str) -> tuple[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    article = soup.select_one("article.doc") or soup.select_one("main") or soup.body
    for sel in ("nav", "script", "style", ".toolbar", ".pagination", ".page-versions"):
        for el in article.select(sel):
            el.decompose()
    for a in article.find_all("a", href=True):
        a["href"] = urljoin(url, a["href"])
    h1 = article.find("h1")
    title = h1.get_text(" ", strip=True) if h1 else (soup.title.get_text(strip=True) if soup.title else "")
    text = md(str(article), heading_style="ATX", bullets="-", strip=["img"])
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return title, text


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="Download ChamSys docs to a local Markdown cache.")
    ap.add_argument("--component", action="append", help="only this component (e.g. magicq); repeatable")
    ap.add_argument("--delay", type=float, default=0.6, help="seconds between requests (default 0.6)")
    ap.add_argument("--refresh", action="store_true", help="re-download pages already cached")
    ap.add_argument("--limit", type=int, help="stop after N pages (testing)")
    args = ap.parse_args(argv)

    urls = sitemap_urls()
    if args.component:
        urls = [u for u in urls if split_url(u)[0] in args.component]
    if args.limit:
        urls = urls[: args.limit]
    print(f"{len(urls)} pages to process")

    catalog = []
    for i, url in enumerate(urls, 1):
        dest = page_file(url)
        component, version, _ = split_url(url)
        if dest.exists() and not args.refresh:
            title = next((l[7:].strip().strip('"') for l in dest.read_text(encoding="utf-8").splitlines()[:6] if l.startswith("title:")), "")
        else:
            try:
                title, body = html_to_markdown(fetch(url), url)
            except Exception as e:  # keep going, report at the end
                print(f"  ! {url}: {e}")
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            safe_title = title.replace('"', "'")
            dest.write_text(
                f'---\nurl: {url}\ncomponent: {component}\nversion: "{version}"\ntitle: "{safe_title}"\n---\n\n{body}\n',
                encoding="utf-8",
            )
            time.sleep(args.delay)
        catalog.append((component, version, title, url))
        if i % 25 == 0:
            print(f"  {i}/{len(urls)}")

    # Catalog = factual metadata only (product, version, title, official URL).
    CATALOG_PATH.parent.mkdir(exist_ok=True)
    with CATALOG_PATH.open("w", encoding="utf-8", newline="\n") as f:
        f.write("component\tversion\ttitle\turl\n")
        for row in sorted(catalog):
            f.write("\t".join(c.replace("\t", " ") for c in row) + "\n")
    print(f"done. catalog -> {CATALOG_PATH}")


if __name__ == "__main__":
    main()
