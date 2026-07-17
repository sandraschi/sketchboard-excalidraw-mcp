# AGENTS.md - sketchboard-excalidraw-mcp
# Generated: 2026-07-17
# Type: MCP Server

> **Fleet-wide instructions are in the canonical file.**
> Read this first:
> `D:\Dev\repos\mcp-central-docs\standards\AGENTS.md`
>
> This file contains only repo-specific overrides.

## Repo: sketchboard-excalidraw-mcp

- **Description**: **Excalidraw canvas + headless-render MCP (v0.1.0)** - fork/merge of `lesleslie/excalidraw-mcp` (canvas workbench bas...
- **Fleet index entry**: `mcp-central-docs\projects\FLEET_INDEX.md`

## Repo-specific notes

<!-- Add overrides here: non-standard test commands, special env vars,
     local quirks, known broken things, non-obvious entry points.
     Keep this under 30 lines. Everything else lives in the fleet standard. -->

- Day 1 scaffold: no `start.ps1`/`start.bat` yet (no webapp/canvas server built). Run via `uv run python -m sketchboard_excalidraw_mcp.server` (stdio).
- Three of four tools (`render_svg`, `mermaid_to_excalidraw`, `batch_render`) are explicit `not_implemented` stubs - see `docs/DESIGN.md` for the real build plan before assuming they work.
- FastMCP version: see `pyproject.toml` (target: fastmcp>=3.2.0)
