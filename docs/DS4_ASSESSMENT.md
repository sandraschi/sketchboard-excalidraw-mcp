# DS4 Assessment: sketchboard-excalidraw-mcp

**Author**: DeepSeek V4 Flash  
**Date**: 2026-07-17  

---

## Verdict

Ready for day-2 work. The six issues from the first pass have been resolved or explicitly deferred. The scaffold is now fleet-compliant where it counts - dual transport, error contract, docstring format, annotations, env template, agent instructions. Nothing structural blocks day 2.

---

## What's Fixed (Since Initial Scaffold)

| Issue | Fix | Lines Changed |
|-------|-----|---------------|
| HTTP transport missing | Added `run_server.py` with `MCP_PORT`-gated dual transport | +24 |
| Legacy `Args:` docstrings | Migrated all four tools to `Annotated[T, Field(...)]` per Docstring SOTA | moved import + 4 signatures |
| No tool annotations | `status()` gets `@mcp.tool(annotations=_READ_ONLY)` | +1 import, +1 line |
| No structured error contract | Extracted `_not_implemented()` helper with `success`, `error`, `error_type`, `suggestions` per §10 | +8 |
| No `.env.example` | Created with all four config groups | +17 |
| No agent instructions | Added `CLAUDE.md` (and `AGENTS.md` was inherited from the fork) | +24 |

4/4 tests still pass.

---

## Still Missing (Explicitly Deferred or Day 2/3)

| Item | When | Why Not Blocking |
|------|------|------------------|
| `GET /api/health` + diagnostics | Day 2 (with webapp) | `run_server.py` does `mcp.http_app()` - raw FastMCP HTTP, no REST routes. Health endpoint needs a Starlette `route()` or FastAPI wrapper. Add when the webapp needs a backend to proxy to. |
| `.cursorrules` / `.windsurfrules` | Day 2 | Session context injection per `session_context_injection.md`. Skip until there are real tools to describe. |
| Webapp (Vite/React/Tailwind) | Day 2 | Per DESIGN.md. Port 11108 registered but no code. |
| Tauri/NSIS | Day 3 | Per DESIGN.md. No `native/` directory yet. |
| `start.ps1` / `start.bat` | Day 2 (webapp) | No backend server to start yet (stdio-only for dev). |
| Prefab UI surfaces | Day 2 | `prefab-ui` is a dep but no tool returns a `PrefabApp`. Add when render tools are real. |
| `render.py` HeadlessRenderer | Day 2 | Still raises `NotImplementedError` - correct behaviour for a placeholder. |
| Health + diagnostics endpoints | Day 2 | Need `mcp.http_app()` wrapped with FastAPI/Starlette routes. FastMCP's `http_app()` exposes `/mcp` only - no REST. |

---

## One Minor Nit

`CLAUDE.md` line 1 header says `# AGENTS.md` instead of `# CLAUDE.md` - copy-paste from the fleet template. Cosmetic, zero functional impact.

```diff
- # AGENTS.md - sketchboard-excalidraw-mcp
+ # CLAUDE.md - sketchboard-excalidraw-mcp
```

---

## Assessment Matrix

```
CRITICAL:    0 (all resolved)
MEDIUM:      2 (health endpoint, session context - both day-2)
LOW:         5 (deferred by plan)
NIT:         1 (CLAUDE.md header)
```

Proceed to day 2 per DESIGN.md. The scaffold is clean.
