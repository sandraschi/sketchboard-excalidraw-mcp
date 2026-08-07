# sketchboard-excalidraw-mcp: design and build plan

## Merge architecture

Base: `lesleslie/excalidraw-mcp` - Python FastMCP + uv already matches fleet
standards; ships the TS canvas server + frontend to extend for the webapp.
It sits close to upstream `yctimlin/mcp_excalidraw`, which has kept iterating
(auto-starting canvas, CLI, skill support) - cherry-pick from the original
where lesleslie's fork has drifted, rather than inheriting anything stale.

Headless render: steal the *approach* from `bassimeledath/excalidraw-render-mcp`,
not the code. That project renders via a warm headless-Chromium singleton
(first render ~3s, ~60ms after) using `exportToSvg`/`exportToBlob` against a
dynamically-imported `@excalidraw/excalidraw` from esm.sh. This repo
reimplements that as a Python tool using Playwright (already fleet-standard)
instead of running a second Node stack. The JS bundle is vendored locally so
rendering works offline and is version-pinned, rather than fetched from a CDN
at runtime.

## Decoupling (load-bearing decision)

Headless render tools MUST work without the canvas server running. That gives
two modes:

1. **Agent batch mode** - render diagrams (e.g. README diagrams for ~200
   fleet repos) with zero UI.
2. **Human interactive mode** - open the canvas/Tauri app for live authorship.

These are not coupled. The Tauri desktop app (human canvas frontend) and the
mcpb-installed Python FastMCP server (for Claude/OpenCode) stay separate
processes talking to the same canvas backend, rather than running the server
as a Tauri sidecar.

## Mermaid conversion

Wrap the official `@excalidraw/mermaid-to-excalidraw` npm package via a small
Node/Bun shim, rather than writing a Mermaid parser. Claude/DeepSeek write
Mermaid far more reliably than raw Excalidraw element JSON, so the value is in
the pipe (Mermaid string in, positioned Excalidraw elements out), not in
reimplementing conversion logic that's already maintained upstream.

## Batch rendering (day 2/3, not day 1)

A single warm Chromium page reused sequentially is fine for one-shot
interactive renders. A batch job over ~200 repos wants a small pool of
browser *contexts* against the one warm instance, not one page doing 200
renders in series - design the queue for that from the start rather than
retrofitting it after the first slow batch run.

## Licensing notes

Both upstream forks are MIT. Excalidraw's canvas library itself is MIT; its
default hand-drawn fonts (Virgil, Excalifont, Nunito) ship under the SIL Open
Font License, which is a separate attribution line once the JS bundle +
fonts are vendored locally (tracked in `NOTICE.md`, not yet written since
vendoring hasn't happened yet).

## Naming

"excalidraw-mcp" collides with the official excalidraw/excalidraw-mcp repo
and at least three community forks. `sketchboard-excalidraw-mcp` was picked
to stay distinguishable for directory submissions (Glama, LobeHub, etc.)
while still being findable by search.

## Open questions before day 2 (from peer review, see docs/DS4_ASSESSMENT.md)

- **Node sidecar for the canvas server**: lesleslie's fork ships the canvas
  server as TypeScript/Node. The fleet Tauri standard bundles backends via
  `bundle.resources` (PyInstaller), not `externalBin`/Node sidecars. If the
  canvas bridge stays Node when it's ported, it needs a prebuilt binary or
  bundled `node_modules` - unresolved, decide before porting the bridge.
- **Fork drift**: lesleslie has drifted from upstream `yctimlin/mcp_excalidraw`
  (see Merge architecture above). Diff the two before building on lesleslie's
  canvas bridge code, and record the delta in `docs/FORK_DIFF.md` so day-2
  work isn't building on an unexamined divergence.

## Build plan (realistic AI-assisted timeline)

- **Day 1** (done, corrected): fleet standardization (uv, ruff, justfile,
  mcpb validate/pack scaffolding), FastMCP server shell with honest
  `not_implemented` tool stubs, port registration. Note: this was a
  clean-room scaffold, not an actual fork/merge of lesleslie - an earlier
  version of this doc and the README claimed the merge had happened when it
  hadn't. Both upstreams are cloned under `external/` for reference;
  canvas-bridge code is not yet ported in.
- **Day 2** (renderer done, rest pending): Playwright headless renderer
  (`render.py`, `render_svg`/`render_png` tools) - ported from
  bassimeledath/excalidraw-render-mcp's TS/agent-browser version. Still
  loads the excalidraw JS bundle from esm.sh at runtime rather than a
  vendored copy (needs a build step with real network access to fetch and
  pin it - not done this pass, see Merge architecture above for why that
  matters). Remaining: webapp scaffold (Vite/React/Tailwind), Mermaid
  conversion shim.
- **Day 3**: Tauri/NSIS desktop packaging, `.excalidrawlib` support, docs +
  demo GIF, batch-render queue, and the two open questions above (Node
  sidecar vs PyInstaller, fork-diff against yctimlin) resolved before the
  canvas bridge is ported.
