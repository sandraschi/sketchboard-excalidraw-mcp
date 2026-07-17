from sketchboard_excalidraw_mcp.server import status, render_svg, mermaid_to_excalidraw, batch_render


def test_status_reports_not_implemented_capabilities():
    result = status()
    assert result["server"] == "sketchboard-excalidraw-mcp"
    assert result["capabilities"]["headless_render"] == "not_implemented"


def test_render_svg_is_honest_about_not_being_implemented():
    result = render_svg(elements_json="[]", output_path="out.svg")
    assert result["success"] is False
    assert result["error_type"] == "not_implemented"


def test_mermaid_to_excalidraw_is_honest_about_not_being_implemented():
    result = mermaid_to_excalidraw(mermaid_source="graph TD; A-->B", output_path="out.svg")
    assert result["success"] is False
    assert result["error_type"] == "not_implemented"


def test_batch_render_is_honest_about_not_being_implemented():
    result = batch_render(repo_list_path="repos.txt", output_dir="out/")
    assert result["success"] is False
    assert result["error_type"] == "not_implemented"
