"""Headless Excalidraw rendering via a warm Playwright/Chromium instance.

Ported from bassimeledath/excalidraw-render-mcp's renderer.ts (TypeScript +
agent-browser) into Python using the official Playwright async API. The
rendering logic itself (convertToExcalidrawElements shorthand support,
viewport/camera handling, scene-bounds math, SVG->PNG via a locator
screenshot) is a faithful port; only the browser-lifecycle plumbing
(agent-browser -> playwright.async_api) and process model (Node singleton ->
Python asyncio singleton with a lock) changed.

KNOWN GAP, not silently skipped: this still loads @excalidraw/excalidraw from
esm.sh at runtime, same as upstream. The DESIGN.md plan calls for vendoring
the bundle locally so rendering works offline and is version-pinned. That
requires a build step that downloads and pins the bundle onto disk with real
network access, which this pass does not do - `status()` reports this
explicitly rather than claiming vendoring is done. Until then this tool
requires outbound network access to esm.sh on first render per process.
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from playwright.async_api import Browser, Page, Playwright, async_playwright

EXCALIDRAW_VERSION = "0.18.0"
EXPORT_PADDING = 20

_BROWSER_INIT_SCRIPT = f"""
(async () => {{
  document.body.innerHTML = '<div id="canvas" style="display:inline-block"></div>';
  document.body.style.margin = "0";
  document.body.style.padding = "0";
  document.body.style.background = "white";

  const {{ convertToExcalidrawElements, exportToSvg }} = await import(
    "https://esm.sh/@excalidraw/excalidraw@{EXCALIDRAW_VERSION}"
  );

  // Virgil font is loaded by Excalidraw internally and inlined by exportToSvg.
  // Wait for all queued font loads (including Virgil) to complete.
  await document.fonts.ready;

  const EXPORT_PADDING = {EXPORT_PADDING};

  function computeSceneBounds(elements) {{
    let minX = Infinity, minY = Infinity;
    for (const el of elements) {{
      if (el.x != null) {{
        minX = Math.min(minX, el.x);
        minY = Math.min(minY, el.y);
        if (el.points && Array.isArray(el.points)) {{
          for (const pt of el.points) {{
            minX = Math.min(minX, el.x + pt[0]);
            minY = Math.min(minY, el.y + pt[1]);
          }}
        }}
      }}
    }}
    return {{ minX: isFinite(minX) ? minX : 0, minY: isFinite(minY) ? minY : 0 }};
  }}

  function sceneToSvgViewBox(vp, sceneMinX, sceneMinY) {{
    return {{
      x: vp.x - sceneMinX + EXPORT_PADDING,
      y: vp.y - sceneMinY + EXPORT_PADDING,
      w: vp.width,
      h: vp.height,
    }};
  }}

  window.renderDiagram = async function(elementsJson, options) {{
    options = options || {{}};
    const scale = options.scale || 2;
    const filesMap = options.files || null;
    const elements = JSON.parse(elementsJson);

    let viewport = null;
    const drawElements = [];
    for (const el of elements) {{
      if (el.type === "cameraUpdate" || el.type === "viewportUpdate") {{
        viewport = {{ x: el.x, y: el.y, width: el.width, height: el.height }};
      }} else {{
        drawElements.push(el);
      }}
    }}

    if (drawElements.length === 0) throw new Error("No drawable elements provided");

    if (viewport && drawElements.length > 0) {{
      let maxX = -Infinity, maxY = -Infinity, elMinX = Infinity, elMinY = Infinity;
      for (const el of drawElements) {{
        if (el.x != null) {{
          elMinX = Math.min(elMinX, el.x);
          elMinY = Math.min(elMinY, el.y);
          maxX = Math.max(maxX, el.x + (el.width || 0));
          maxY = Math.max(maxY, el.y + (el.height || 0));
        }}
      }}
      const camRight = viewport.x + viewport.width;
      const camBottom = viewport.y + viewport.height;
      if (maxX < viewport.x || elMinX > camRight || maxY < viewport.y || elMinY > camBottom) {{
        console.warn("WARNING: No elements visible in camera viewport.");
      }}
    }}

    const withLabelDefaults = drawElements.map(function(el) {{
      return el.label
        ? Object.assign({{}}, el, {{ label: Object.assign({{ textAlign: "center", verticalAlign: "middle" }}, el.label) }})
        : el;
    }});

    const excalidrawEls = convertToExcalidrawElements(withLabelDefaults, {{ regenerateIds: false }})
      .map(function(el) {{ return el.type === "text" ? Object.assign({{}}, el, {{ fontFamily: 1 }}) : el; }});

    const svg = await exportToSvg({{
      elements: excalidrawEls,
      appState: {{ viewBackgroundColor: "#ffffff", exportBackground: true }},
      files: filesMap,
      exportPadding: EXPORT_PADDING,
      skipInliningFonts: false,
    }});

    if (viewport) {{
      const bounds = computeSceneBounds(drawElements);
      const vb = sceneToSvgViewBox(viewport, bounds.minX, bounds.minY);
      svg.setAttribute("viewBox", vb.x + " " + vb.y + " " + vb.w + " " + vb.h);
    }}

    const w = viewport ? viewport.width * scale : parseInt(svg.getAttribute("width") || "800");
    const h = viewport ? viewport.height * scale : parseInt(svg.getAttribute("height") || "600");
    svg.setAttribute("width", String(w));
    svg.setAttribute("height", String(h));
    svg.style.width = w + "px";
    svg.style.height = h + "px";

    const svgMarkup = new XMLSerializer().serializeToString(svg);

    const canvas = document.getElementById("canvas");
    canvas.innerHTML = "";
    canvas.appendChild(svg);

    return {{
      width: w,
      height: h,
      svg: svgMarkup,
      elementCount: excalidrawEls.length,
      inputCount: drawElements.length,
    }};
  }};

  window.__RENDER_READY__ = true;
}})()
"""


class RenderError(RuntimeError):
    """Raised when the headless render pipeline fails in a way callers should see."""


class HeadlessRenderer:
    """Warm, reusable headless-Chromium renderer for Excalidraw element JSON.

    One instance lives for the life of the MCP process: the first render
    pays browser-launch + esm.sh module-load cost (a few seconds), later
    renders reuse the same page (tens of ms) - matching the bassimeledath
    approach this was ported from. Not thread-safe across event loops; the
    internal lock only guards concurrent coroutines on one loop.
    """

    def __init__(self) -> None:
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._page: Page | None = None
        self._ready = False
        self._lock = asyncio.Lock()

    async def _launch(self) -> None:
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(headless=True)
        self._page = await self._browser.new_page()
        # Navigate to esm.sh so relative module imports resolve correctly -
        # same reason bassimeledath's version does this rather than using
        # about:blank or a data: URL.
        await self._page.goto("https://esm.sh", wait_until="domcontentloaded")
        await self._page.evaluate(_BROWSER_INIT_SCRIPT)
        ready = await self._page.evaluate("() => globalThis.__RENDER_READY__ === true")
        if not ready:
            raise RenderError("Excalidraw failed to initialize in headless Chromium")
        self._ready = True

    async def _close_unlocked(self) -> None:
        if self._browser is not None:
            try:
                await self._browser.close()
            except Exception:
                pass
        if self._playwright is not None:
            try:
                await self._playwright.stop()
            except Exception:
                pass
        self._page = None
        self._browser = None
        self._playwright = None
        self._ready = False

    async def _ensure_ready(self) -> Page:
        async with self._lock:
            if self._ready and self._page is not None:
                try:
                    await self._page.evaluate("() => true")
                    return self._page
                except Exception:
                    await self._close_unlocked()
            await self._launch()
            assert self._page is not None
            return self._page

    async def close(self) -> None:
        async with self._lock:
            await self._close_unlocked()

    async def _render(self, elements_json: str, scale: float) -> dict[str, Any]:
        page = await self._ensure_ready()
        try:
            return await page.evaluate(
                "([json, opts]) => window.renderDiagram(json, opts)",
                [elements_json, {"scale": scale}],
            )
        except Exception as exc:  # noqa: BLE001 - surfaced to the MCP caller as-is
            raise RenderError(f"Excalidraw render failed: {exc}") from exc

    async def render_to_svg(self, elements_json: str, output_path: str) -> dict[str, Any]:
        """Render elements to an SVG file at scale 1 (vector, no upscaling)."""
        result = await self._render(elements_json, scale=1)
        dest = Path(output_path).resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(result["svg"], encoding="utf-8")
        return {
            "path": str(dest),
            "width": result["width"],
            "height": result["height"],
            "element_count": result["elementCount"],
            "input_count": result["inputCount"],
        }

    async def render_to_png(
        self, elements_json: str, output_path: str, scale: float = 2
    ) -> dict[str, Any]:
        """Render elements to a PNG file via a screenshot of the rendered SVG node."""
        page = await self._ensure_ready()
        result = await self._render(elements_json, scale=scale)
        dest = Path(output_path).resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        locator = page.locator("#canvas > svg")
        await locator.wait_for(state="visible", timeout=10_000)
        await locator.screenshot(path=str(dest))
        return {
            "path": str(dest),
            "width": result["width"],
            "height": result["height"],
            "element_count": result["elementCount"],
            "input_count": result["inputCount"],
        }


_renderer: HeadlessRenderer | None = None


def get_renderer() -> HeadlessRenderer:
    """Return the process-wide singleton renderer, creating it on first use."""
    global _renderer
    if _renderer is None:
        _renderer = HeadlessRenderer()
    return _renderer


async def shutdown_renderer() -> None:
    """Close the singleton renderer's browser, if one was ever created."""
    global _renderer
    if _renderer is not None:
        await _renderer.close()
        _renderer = None
