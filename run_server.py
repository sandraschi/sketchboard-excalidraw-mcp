"""PyInstaller entry point - dual transport (stdio for Claude Desktop, HTTP for Tauri).

Not exercised by a real PyInstaller build yet (day 3 work) but present now so the
dual-transport contract is correct from day 1, per
mcp-central-docs/standards/rules/tauri_nsis_building.md.
"""

import os
import sys

sys.path.insert(0, ".")

from sketchboard_excalidraw_mcp.server import main, mcp  # noqa: E402

port = os.environ.get("MCP_PORT") or os.environ.get("PORT")

if port:
    import uvicorn

    host = os.environ.get("MCP_HOST", "127.0.0.1")
    app = mcp.http_app()
    uvicorn.run(app, host=host, port=int(port), log_level="info")
else:
    main()
