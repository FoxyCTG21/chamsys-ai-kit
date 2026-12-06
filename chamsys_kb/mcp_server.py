"""MCP server (stdio) exposing the local ChamSys docs index to any MCP-capable AI client."""
from __future__ import annotations

try:  # mcp >= 2
    from mcp.server.mcpserver import MCPServer as FastMCP
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP

from . import search as kb

mcp = FastMCP("chamsys-docs")


@mcp.tool()
def chamsys_list_products() -> str:
    """List ChamSys products/versions available in the local docs index (component, version, page count)."""
    return "\n".join(f"{c}\t{v or '-'}\t{n} pages" for c, v, n in kb.products())


@mcp.tool()
def chamsys_search(query: str, component: str = "", version: str = "", limit: int = 6) -> str:
    """Search the official ChamSys docs (MagicQ, QuickQ, MediaMaster, GeNetix, MagicVis...).

    Args:
        query: natural-language or keyword query, in English (the docs are English).
        component: optional product slug, e.g. 'magicq', 'quickq', 'mediamaster', 'genetix'.
        version: optional version, e.g. '1.9.9.x'.
        limit: max results.
    Always cite the returned URL when answering.
    """
    hits = kb.search(query, component or None, version or None, limit)
    if not hits:
        return "No results. Try other keywords or drop the component/version filter."
    return "\n\n".join(
        f"[{h.component} {h.version}] {h.title} - {h.heading}\n{h.url}\n{h.snippet}" for h in hits
    )


@mcp.tool()
def chamsys_get_page(ref: str, max_chars: int = 20000) -> str:
    """Return the full text of a docs page from the local cache.

    Args:
        ref: official docs URL (anchor allowed) or 'component/version/page', e.g. 'magicq/1.9.9.x/manual/busking'.
    """
    return kb.get_page(ref, max_chars)


def run() -> None:
    mcp.run()


if __name__ == "__main__":
    run()
