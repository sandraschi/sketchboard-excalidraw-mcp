"""sketchboard-excalidraw-mcp FastMCP server.

Day 1 scaffold. Real work landing across the plan:
  - Day 1 (this): fork/merge lesleslie's canvas server, fleet standardization, server shell.
  - Day 2: Playwright headless render tool (ported from bassimeledath's Chromium/exportToSvg
    approach), webapp.
  - Day 3: Tauri/NSIS desktop app, docs, demo GIF.

Nothing in this file claims to render, convert, or persist anything yet. Tools that are not
real are registered with an explicit not_implemented result, per fleet Implementation Honesty
Standard, not silently mocked.
"""

from __future__ import annotations

from fastmcp import FastMCP

mcp = FastMCP(
    name="sketchboard-excalidraw-mcp",
    instructions=(
        "Excalidraw canvas authorship and headless-render MCP server. "
        "Canvas/interactive tools require the canvas server (see webapp/); "
        "render tools are designed to work standalone for batch use."
    ),
)


@mcp.tool()
def status() -> dict:
    """Report server identity and which capability groups are wired up yet.

    This is the one real tool in the day-1 scaffold. Everything else below
    is registered but returns not_implemented until day 2/3 work lands.
    """
    return {
        "server": "sketchboard-excalidraw-mcp",
        "version": "0.1.0",
        "capabilities": {
            "canvas_bridge": "not_implemented",
            "headless_render": "not_implemented",
            "mermaid_convert": "not_implemented",
            "excalidrawlib": "not_implemented",
            "batch_render": "not_implemented",
        },
    }


@mcp.tool()
def render_svg(elements_json: str, output_path: str) -> dict:
    """Render Excalidraw element JSON to SVG via headless Chromium (Playwright).

    NOT IMPLEMENTED YET. Day 2 work: port bassimeledath's warm-Chromium
    exportToSvg approach into sketchboard_excalidraw_mcp/render.py using a
    locally vendored excalidraw JS bundle (no CDN dependency at runtime).
    """
    return {
        "status": "not_implemented",
        "reason": "Headless render pipeline lands day 2 (see docs/DESIGN.md).",
    }


@mcp.tool()
def mermaid_to_excalidraw(mermaid_source: str, output_path: str) -> dict:
    """Convert a Mermaid diagram to Excalidraw elements and optionally render it.

    NOT IMPLEMENTED YET. Planned to wrap the official
    @excalidraw/mermaid-to-excalidraw npm package via a small Node/Bun
    shim rather than reimplementing Mermaid parsing.
    """
    return {
        "status": "not_implemented",
        "reason": "Wraps @excalidraw/mermaid-to-excalidraw, not yet wired.",
    }


@mcp.tool()
def batch_render(repo_list_path: str, output_dir: str) -> dict:
    """Batch-render README diagrams across a list of fleet repos.

    NOT IMPLEMENTED YET. Day 2/3 work: browser-context pool over the one
    warm Chromium instance (not one page reused sequentially), so a
    200-repo run doesn't serialize behind a single tab.
    """
    return {
        "status": "not_implemented",
        "reason": "Batch render queue lands after single-render path is proven.",
    }


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
