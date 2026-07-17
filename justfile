# sketchboard-excalidraw-mcp justfile
# Day 1 scaffold - dev/test recipes real, release recipes are placeholders
# pending mcpb packaging pass (day 2/3).

default:
    @just --list

sync:
    uv sync --extra dev

test:
    uv run pytest

lint:
    uv run ruff check .

fmt:
    uv run ruff format .

run:
    uv run python -m sketchboard_excalidraw_mcp.server

release-dry:
    @echo "release-dry: not implemented yet - mcpb packaging lands day 2/3"

release:
    @echo "release: not implemented yet - mcpb packaging lands day 2/3"
