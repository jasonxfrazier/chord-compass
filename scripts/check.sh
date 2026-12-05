#!/usr/bin/env bash

set -euo pipefail

echo "=== Checking dependencies ==="
uv sync --locked --dev

echo "=== Checking Ruff linting ==="
uv run ruff check .

echo "=== Checking Ruff formatting ==="
uv run ruff format --check .

echo "=== Running tests ==="
PYTHONDONTWRITEBYTECODE=1 uv run pytest -v -p no:cacheprovider

echo "=== All checks passed ==="