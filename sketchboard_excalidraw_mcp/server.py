"""sketchboard-excalidraw-mcp FastMCP server.

Day 1 scaffold. Real work landing across the plan:
  - Day 1 (this): fork/merge lesleslie's canvas server, fleet standardization, server shell.
  - Day 2: Playwright headless render tool (ported from bassimeledath's Chromium/exportToSvg
    approach), webapp.
  - Day 3: Tauri/NSIS desktop app, docs, demo GIF.

Nothing in this file claims to render, convert, or persist anything yet. Tools that are not
real return an explicit not_implemented error contract (success=False, error_type set,
recovery_options), per fleet Implementation Honesty Standard - not a silent no-op.
"""

from __future__ import annotations

import atexit
import asyncio
from typing import Annotated

from fastmcp import FastMCP
from pydantic import Field

from sketchboard_excalidraw_mcp.render import RenderError, get_renderer, shutdown_renderer

_READ_ONLY = {"readonly": True}

mcp = FastMCP(
    name="sketchboard-excalidraw-mcp",
    instructions=(
        "Excalidraw canvas authorship and headless-render MCP server. "
        "Canvas/interactive tools require the canvas server (see webapp/); "
        "render tools are designed to work standalone for batch use."
    ),
)


def _close_renderer_on_exit() -> None:
    """Best-effort Chromium cleanup on process exit.

    atexit runs outside any event loop, so this spins up a short-lived one
    just to await the async close - fine for a one-shot shutdown, not a
    pattern to reuse elsewhere in this codebase.
    """
    try:
        asyncio.run(shutdown_renderer())
    except Exception:
        pass


atexit.register(_close_renderer_on_exit)


def _not_implemented(reason: str) -> dict:
    """Shared not_implemented error contract - see TOOL_DESIGN_STANDARDS.md #10."""
    return {
        "success": False,
        "error": reason,
        "error_type": "not_implemented",
        "suggestions": ["See docs/DESIGN.md for the day 2/3 build plan."],
    }


@mcp.tool(annotations=_READ_ONLY)
def status() -> dict:
    """Report server identity and which capability groups are wired up yet.

    This is the one real tool in the day-1 scaffold - everything else is
    registered but returns an explicit not_implemented result.

    ## Return Format
    {"server": str, "version": str, "capabilities": dict[str, str]}

    ## Examples
    status()
    """
    return {
        "server": "sketchboard-excalidraw-mcp",
        "version": "0.1.0",
        "capabilities": {
            "canvas_bridge": "not_implemented",
            "headless_render": "implemented (esm.sh CDN at runtime; local vendoring pending, see docs/DESIGN.md)",
            "mermaid_convert": "not_implemented",
            "excalidrawlib": "not_implemented",
            "batch_render": "not_implemented",
        },
    }


@mcp.tool()
async def render_svg(
    elements_json: Annotated[str, Field(description="Excalidraw elements as a JSON array string.")],
    output_path: Annotated[str, Field(description="Path to write the output SVG file.")],
) -> dict:
    """Render Excalidraw element JSON to an SVG file via headless Chromium.

    Ported from bassimeledath/excalidraw-render-mcp's renderer.ts. Accepts the
    same shorthand element format (passed through convertToExcalidrawElements),
    including optional cameraUpdate/viewportUpdate pseudo-elements to control
    the exported viewBox. First call per process pays browser-launch cost
    (a few seconds); later calls reuse the warm Chromium page.

    Requires outbound network access to esm.sh on first render - the JS
    bundle is not yet vendored locally (see docs/DESIGN.md).

    ## Return Format
    Success: {"success": True, "path": str, "width": int, "height": int,
              "element_count": int, "input_count": int}
    Failure: {"success": False, "error": str, "error_type": "render_error"}

    ## Examples
    render_svg(elements_json='[{"type":"rectangle","x":0,"y":0,"width":100,"height":80}]',
               output_path="C:/temp/box.svg")
    """
    try:
        result = await get_renderer().render_to_svg(elements_json, output_path)
        return {"success": True, **result}
    except RenderError as exc:
        return {"success": False, "error": str(exc), "error_type": "render_error"}


@mcp.tool()
async def render_png(
    elements_json: Annotated[str, Field(description="Excalidraw elements as a JSON array string.")],
    output_path: Annotated[str, Field(description="Path to write the output PNG file.")],
    scale: Annotated[float, Field(description="Output scale factor (2 = retina).")] = 2,
) -> dict:
    """Render Excalidraw element JSON to a PNG file via headless Chromium.

    Same pipeline as render_svg, plus a screenshot of the rendered SVG node
    at the given scale. Ported from bassimeledath/excalidraw-render-mcp's
    renderToPng.

    ## Return Format
    Success: {"success": True, "path": str, "width": int, "height": int,
              "element_count": int, "input_count": int}
    Failure: {"success": False, "error": str, "error_type": "render_error"}
    """
    try:
        result = await get_renderer().render_to_png(elements_json, output_path, scale=scale)
        return {"success": True, **result}
    except RenderError as exc:
        return {"success": False, "error": str(exc), "error_type": "render_error"}


@mcp.tool()
def mermaid_to_excalidraw(
    mermaid_source: Annotated[str, Field(description="Mermaid diagram source text.")],
    output_path: Annotated[str, Field(description="Path to write the converted/rendered output.")],
) -> dict:
    """Convert a Mermaid diagram to Excalidraw elements and optionally render it.

    NOT IMPLEMENTED YET. Planned to wrap the official
    @excalidraw/mermaid-to-excalidraw npm package via a small Node/Bun
    shim rather than reimplementing Mermaid parsing.

    ## Return Format
    {"success": False, "error": str, "error_type": "not_implemented", "suggestions": list[str]}
    """
    return _not_implemented("Wraps @excalidraw/mermaid-to-excalidraw, not yet wired.")


@mcp.tool()
def batch_render(
    repo_list_path: Annotated[str, Field(description="Path to a text file listing one repo per line.")],
    output_dir: Annotated[str, Field(description="Directory to write rendered diagrams into.")],
) -> dict:
    """Batch-render README diagrams across a list of fleet repos.

    NOT IMPLEMENTED YET. Day 2/3 work: browser-context pool over the one
    warm Chromium instance (not one page reused sequentially), so a
    200-repo run doesn't serialize behind a single tab.

    ## Return Format
    {"success": False, "error": str, "error_type": "not_implemented", "suggestions": list[str]}
    """
    return _not_implemented("Batch render queue lands after single-render path is proven.")


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
