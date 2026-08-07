from sketchboard_excalidraw_mcp.server import (
    batch_render,
    mermaid_to_excalidraw,
    status,
)


def test_status_reports_render_as_implemented_with_caveat():
    result = status()
    assert result["server"] == "sketchboard-excalidraw-mcp"
    assert result["capabilities"]["headless_render"].startswith("implemented")
    assert result["capabilities"]["canvas_bridge"] == "not_implemented"


def test_mermaid_to_excalidraw_is_honest_about_not_being_implemented():
    result = mermaid_to_excalidraw(mermaid_source="graph TD; A-->B", output_path="out.svg")
    assert result["success"] is False
    assert result["error_type"] == "not_implemented"


def test_batch_render_is_honest_about_not_being_implemented():
    result = batch_render(repo_list_path="repos.txt", output_dir="out/")
    assert result["success"] is False
    assert result["error_type"] == "not_implemented"
