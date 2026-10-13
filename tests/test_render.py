"""Integration tests for the headless renderer.

These launch real headless Chromium and fetch @excalidraw/excalidraw from
esm.sh (see render.py's KNOWN GAP note - not yet vendored locally), so they
are slow (first render ~3s) and require outbound network access. Excluded
from the default `just test` run; run explicitly with:

    uv run pytest -m render_integration
"""

from __future__ import annotations

import json

import pytest

from sketchboard_excalidraw_mcp.render import HeadlessRenderer

pytestmark = pytest.mark.render_integration


@pytest.fixture
async def renderer():
    r = HeadlessRenderer()
    yield r
    await r.close()


@pytest.mark.asyncio
async def test_render_to_svg_writes_file(tmp_path, renderer: HeadlessRenderer):
    elements = json.dumps([{"type": "rectangle", "x": 0, "y": 0, "width": 100, "height": 80}])
    dest = tmp_path / "box.svg"

    result = await renderer.render_to_svg(elements, str(dest))

    assert dest.exists()
    assert dest.read_text(encoding="utf-8").startswith("<svg")
    assert result["element_count"] == 1
    assert result["input_count"] == 1


@pytest.mark.asyncio
async def test_render_to_png_writes_file(tmp_path, renderer: HeadlessRenderer):
    elements = json.dumps([{"type": "ellipse", "x": 10, "y": 10, "width": 50, "height": 50}])
    dest = tmp_path / "circle.png"

    result = await renderer.render_to_png(elements, str(dest), scale=2)

    assert dest.exists()
    assert dest.stat().st_size > 0
    assert result["element_count"] == 1


@pytest.mark.asyncio
async def test_second_render_reuses_warm_page(tmp_path, renderer: HeadlessRenderer):
    elements = json.dumps([{"type": "rectangle", "x": 0, "y": 0, "width": 20, "height": 20}])
    await renderer.render_to_svg(elements, str(tmp_path / "first.svg"))
    page_before = renderer._page

    await renderer.render_to_svg(elements, str(tmp_path / "second.svg"))

    assert renderer._page is page_before
