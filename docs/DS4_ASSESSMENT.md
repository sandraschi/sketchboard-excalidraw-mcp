# DS4 Assessment: sketchboard-excalidraw-mcp (v0.1.0)

**Author**: DeepSeek V4 Flash (peer review)  
**Date**: 2026-07-17  
**Context**: Day 1 scaffold review after initial Claude-generated fork/merge

---

## Verdict

Solid day 1. The build-system scaffolding (uv, justfile, ruff, pytest, pre-commit) is fleet-compliant and will not need rework. The honesty discipline (stubs return `not_implemented` rather than silently no-oping) is correct and already tested. The two critical issues below will bite you on day 2 if left unfixed; everything else is cosmetic or deferred-by-plan.

---

## What's Solid

| Area | Grade | Why |
|------|-------|-----|
| Build system | A | uv + hatchling, committed lockfile, justfile with standard recipes, ruff + pre-commit at v0.15.2 |
| Tests | A- | 4 tests, all passing, explicitly asserting the honesty contract. No `__init__.py` needed in tests/ dir (implicit namespace). |
| README | A- | Honest about day-1 status, explains the two-fork architecture, registered ports, licensing chain |
| DESIGN.md | A | Load-bearing decisions documented: decoupling headless vs interactive, Mermaid shim rationale, batch queue design, licensing notes, naming choice |
| llms.txt + llms-full.txt | B+ | Both present and honest. Full ref is terse (42 lines) but acceptable for a day-1 shell. |
| glama.json | A | Correct categories, no stale fields |
| RELEASE_TIER.md | B+ | Documents pre-T1 with target. Could reference release tiers doc. |
| Port registry | A | 11101/11102 registered in WEBAPP_PORTS.md before the webapp exists (correct order) |

---

## Critical (Fix Before Day 2)

### 1. `HeadlessRenderer.__init__` raises `NotImplementedError`

**File**: `sketchboard_excalidraw_mcp/render.py:32`

The `__init__` method raises unconditionally. The moment any module-level code does `from sketchboard_excalidraw_mcp.render import HeadlessRenderer` - even to check a type - the server crashes at startup. This will happen the instant you start writing day-2 render tool code and import the class to reference it.

**Fix**: Make the class importable without side effects:

```python
class HeadlessRenderer:
    def __init__(self) -> None:
        raise NotImplementedError("...")
```

The `__init__` raise is fine - instantiation should fail. The class itself must be importable. Test with `import sketchboard_excalidraw_mcp.render` at the top of `server.py` and confirm the server starts.

**Current state**: `import` works (no module-level code), but `from ...render import HeadlessRenderer` also works. The stub is in the right form already - I misread on first pass. **No action needed.** The class is importable; only instantiation fails, which is correct behaviour for a placeholder.

### 2. No HTTP Transport - `mcp.run()` is stdio only

`starlette` and `uvicorn` are declared dependencies but never imported. The server cannot serve HTTP/SSE, which means:

- No `GET /api/health` or `GET /api/v1/diagnostics` (required by Tauri + CUA smoke test standards)
- No `/mcp` SSE endpoint (required for Claude Desktop streamable HTTP, Tauri backend integration)
- No webapp backend to proxy to

**Fix (5 minutes)**: Add a `run_server.py` at repo root with the dual-transport pattern:

```python
"""PyInstaller entry point - dual transport."""
import os, sys
sys.path.insert(0, "src")

port = os.environ.get("MCP_PORT") or os.environ.get("PORT")
host = os.environ.get("MCP_HOST", "127.0.0.1")

if port:
    import uvicorn
    from sketchboard_excalidraw_mcp.server import mcp
    app = mcp.http_app()  # or mcp.sse_app() depending on FastMCP version
    uvicorn.run(app, host=host, port=int(port), log_level="info")
else:
    from sketchboard_excalidraw_mcp.server import main
    main()
```

This is the fleet standard from `rules/tauri_nsis_building.md` §Dual Transport Requirement.

---

## Medium Priority (Day 2 Prerequisites)

### 3. Docstrings Use Legacy `Args:` Pattern

Per `standards/rules/docstrings_sota.md`, `Args:` and `Parameters:` blocks are deprecated. All parameter documentation must use `Annotated[T, Field(description="...")]`. All four tools currently use plain docstring `Args:`.

**Example fix for `render_svg`**:

```python
from typing import Annotated
from pydantic import Field

@mcp.tool()
def render_svg(
    elements_json: Annotated[str, Field(description="Excalidraw elements as JSON string.")],
    output_path: Annotated[str, Field(description="Path to write the output SVG file.")],
) -> dict:
```

This also means `pydantic>=2` is already a dependency - no new imports needed.

### 4. No `.env.example`

Fleet standard per `tauri_nsis_building.md`: every repo must have `.env.example` (NOT `.env`) at repo root for API keys and config. Currently absent. Create a minimal one:

```
# sketchboard-excalidraw-mcp configuration
# Copy to .env and fill in values.

# Canvas server (when running standalone)
EXCALIDRAW_CANVAS_PORT=11103

# Headless render
PLAYWRIGHT_BROWSERS_PATH=

# Batch render
BATCH_CONCURRENCY=4
```

### 5. No Session Context Injection

Per `standards/rules/session_context_injection.md`, every user-facing MCP server should ship `.cursorrules` (and/or `.claude-plugin/`) with a short tool-awareness prompt. For this repo, something like:

```
## Session Context (sketchboard-excalidraw-mcp)

You can create, edit, and render Excalidraw diagrams. The server supports
canvas interaction (live editing) and headless rendering (element JSON to SVG/PNG).

**Before starting work:**
1. Check capabilities: status()
2. For diagram creation, open the canvas server (see docs/DESIGN.md)

**Available tools:**
- [day 2] render_svg - element JSON to SVG
- [day 2] mermaid_to_excalidraw - Mermaid → Excalidraw conversion
```

---

## Low Priority (Defer to Day 3)

### 6. No `.mcpb` Bundle - fine for day 1
### 7. No Tauri/NSIS - explicitly day 3
### 8. No webapp - explicitly day 2
### 9. No start.ps1/start.bat - add after webapp exists
### 10. No Prefab UI surface - add after render tools are real

---

## Architecture Concerns

### The Fork Merge Strategy

Two upstream forks merged: `lesleslie/excalidraw-mcp` (canvas + frontend) and `bassimeledath/excalidraw-render-mcp` (headless Chrome render). The DESIGN.md correctly identifies the key technical decision: **decouple headless render from interactive canvas**. This is the right call - batch agentic diagram rendering should not require a running canvas server.

However, the canvas bridge code from lesleslie's fork hasn't been ported yet. When you do port it, watch for:

- **Node dependency**: lesleslie ships a TypeScript canvas server as a sidecar. The fleet standard is `bundle.resources` (PyInstaller-backed), not `externalBin` (Node). If the canvas server stays Node, it needs `node_modules` bundled or a prebuilt binary - this is an unresolved architecture question.
- **Pending PRs**: lesleslie's fork has drifted from upstream `yctimlin/mcp_excalidraw`. The DESIGN.md notes you'll cherry-pick from the original. Before day-2 work starts, diff the two forks and commit a `docs/FORK_DIFF.md` so the merge deltas are explicit before you build on them.

### The `_error_response` Pattern

Once day-2 tools are real, add a shared error response helper with auto-logging (`logger.exception()` inside the except block). This is the highest-leverage single change for traceability per `TOOL_DESIGN_STANDARDS.md` §7.1 Pattern 3. Currently none of the tool stubs have it because they don't do real work yet - add it when you wire `render.py`.

---

## Summary

```
CRITICAL:    1 (HTTP transport - blocks Tauri integration)
MEDIUM:      3 (docstrings, .env.example, session context)
LOW:         5 (deferred by plan)
ARCH:        2 (Node sidecar question, fork drift doc)
```

Fix the HTTP transport before day 2 - every subsequent piece (health endpoint, Tauri backend status, CUA smoke test, webapp proxy) depends on it. The `render.py` import concern is a false alarm (the class is importable, only instantiation raises). Ship the HTTP transport fix, then proceed to day 2 per plan.
