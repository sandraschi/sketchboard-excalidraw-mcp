"""Headless Excalidraw rendering via a warm Playwright/Chromium instance.

NOT IMPLEMENTED. This module is a placeholder for day 2 work.

Design (see docs/DESIGN.md for the full writeup):
  - A single warm Chromium instance, launched lazily on first render (matches
    bassimeledath's excalidraw-render-mcp approach: slow first render ~3s,
    ~60ms after).
  - The excalidraw JS bundle is vendored locally under
    sketchboard_excalidraw_mcp/vendor/ instead of loaded from a CDN, so
    renders work offline and are version-pinned. Bundling the SIL-licensed
    default fonts (Virgil/Excalifont/Nunito) alongside it needs its own
    attribution line in NOTICE.md, separate from the code credit to
    lesleslie/yctimlin/bassimeledath.
  - exportToSvg()/exportToBlob() are called against the vendored bundle;
    Playwright takes the PNG screenshot when a raster output is requested.
  - For batch use (e.g. rendering README diagrams across 200 fleet repos),
    renders should run through a pool of browser *contexts* against the one
    warm instance, not one page reused sequentially - a queue design belongs
    here before the first large batch run, not retrofitted after it's slow.
  - This module must work with the canvas server NOT running. Canvas
    interactivity and headless rendering are deliberately decoupled.
"""

from __future__ import annotations


class HeadlessRenderer:
    """Placeholder. Real implementation lands day 2."""

    def __init__(self) -> None:
        raise NotImplementedError(
            "HeadlessRenderer is not implemented yet - see docs/DESIGN.md"
        )
