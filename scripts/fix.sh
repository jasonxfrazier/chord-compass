#!/usr/bin/env bash

set -euo pipefail

echo "=== Syncing dependencies ==="
uv sync --locked --dev

echo "=== Fixing Ruff lint violations ==="
uv run ruff check --fix .

echo "=== Applying Ruff formatting ==="
uv run ruff format .

echo "=== Running tests ==="
PYTHONDONTWRITEBYTECODE=1 uv run pytest -v -p no:cacheprovider

echo "=== All checks passed ==="