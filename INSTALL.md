# Install

**Status: day 1 scaffold.** There is no one-click naked-PC install yet - no
`start.bat`/`start.ps1`, no webapp, no `.mcpb` release. Core tools
(`render_svg`, `mermaid_to_excalidraw`, `batch_render`) are stubs. This is a
dev-only install for now.

## Option A: dev checkout (current, only option)

Requires: [uv](https://docs.astral.sh/uv/), Python 3.11+.

```powershell
git clone https://github.com/sandraschi/sketchboard-excalidraw-mcp.git
cd sketchboard-excalidraw-mcp
uv sync --extra dev
uv run pytest
```

Register with an MCP client (stdio transport) pointing at:

```powershell
uv run python -m sketchboard_excalidraw_mcp.server
```

## Option B: naked-PC one-click install (not built yet)

Planned for day 2/3 once the canvas server and webapp land, following the
fleet's `start.ps1` + `Require-Command` pattern
([NAKED_PC_INSTALL_STANDARD.md](../mcp-central-docs/standards/NAKED_PC_INSTALL_STANDARD.md)).

## Option C: `.mcpb` bundle for Claude Desktop (not built yet)

Planned once `render_svg` is real - packaging a server whose only tools
return `not_implemented` isn't worth shipping as a Claude Desktop bundle yet.
