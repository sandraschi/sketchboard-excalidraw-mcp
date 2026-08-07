set windows-shell := ["powershell.exe", "-NoProfile", "-Command"]

# sketchboard-excalidraw-mcp justfile
# Day 1 scaffold - dev/test recipes real, release recipes are placeholders
# pending mcpb packaging pass (day 2/3).

default:
    @just --list

sync:
    uv sync --extra dev

# One-time per machine: installs the actual Chromium binary Playwright drives.
# `uv sync` only installs the Python package, not the browser.
playwright-install:
    uv run playwright install chromium

test:
    uv run pytest

# Real renderer tests: launches headless Chromium, fetches from esm.sh.
# Slow (~3s first render) and needs network - excluded from `just test`.
test-render:
    uv run pytest -m render_integration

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

# Bootstrap: install dev deps + pre-commit hook
bootstrap:
    uv sync --group dev
    uv run pre-commit install
    Write-Host "Pre-commit hooks installed." -ForegroundColor Green