from __future__ import annotations

import argparse
import sys

from . import crawl, index, search


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="chamsys_kb", description="Local knowledge base of the official ChamSys docs.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("sync", help="download docs (polite crawl) and rebuild the index")
    s.add_argument("--component", action="append")
    s.add_argument("--refresh", action="store_true")

    sub.add_parser("index", help="rebuild the index from the local cache")

    q = sub.add_parser("search", help="search the docs")
    q.add_argument("query")
    q.add_argument("-c", "--component")
    q.add_argument("-v", "--version")
    q.add_argument("-n", type=int, default=6)

    g = sub.add_parser("get", help="print a cached page (URL or component/version/page)")
    g.add_argument("ref")
    g.add_argument("--max-chars", type=int, default=20000)

    sub.add_parser("list", help="list products/versions in the index")
    sub.add_parser("serve", help="run the MCP server (stdio)")

    a = ap.parse_args()
    if a.cmd == "sync":
        argv = []
        for c in a.component or []:
            argv += ["--component", c]
        if a.refresh:
            argv.append("--refresh")
        crawl.main(argv)
        print(f"indexed {index.build()} chunks")
    elif a.cmd == "index":
        print(f"indexed {index.build()} chunks")
    elif a.cmd == "search":
        for i, h in enumerate(search.search(a.query, a.component, a.version, a.n), 1):
            ver = f" {h.version}" if h.version else ""
            print(f"{i}. [{h.component}{ver}] {h.title} - {h.heading}\n   {h.url}\n   {h.snippet}\n")
    elif a.cmd == "get":
        print(search.get_page(a.ref, a.max_chars))
    elif a.cmd == "list":
        for comp, ver, n in search.products():
            print(f"{comp}\t{ver or '-'}\t{n} pages")
    elif a.cmd == "serve":
        from .mcp_server import run

        run()


if __name__ == "__main__":
    main()
