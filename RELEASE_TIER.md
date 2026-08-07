# Release Tier

**Current status: pre-T1 (render tools real, not yet packaged).**

- T1 (MCPB only): pending - `render_svg`/`render_png` are implemented and
  tested (see `tests/test_render.py`, run via `just test-render`), but
  `mcpb pack` has not been run and the Chromium dependency isn't bundled.
  `mermaid_to_excalidraw` and `batch_render` remain `not_implemented` stubs.
- T2 (webapp): pending - webapp/ not yet created.
- T3 (desktop NSIS): pending - Tauri packaging not started.

Target: T1 once mcpb packaging + Chromium bundling is done; T2/T3 after the
canvas bridge and Tauri work land.
