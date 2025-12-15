#!/usr/bin/env bash
set -euo pipefail

# Helper to format and lint the documentation surface without modifying other files.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

DOCS_PATHS='README.md docs/*.md docs/**/*.md schema/**/*.md'

echo "[format-docs] Running prettier on prose..."
npx prettier --prose-wrap always --print-width 80 --write README.md "docs/*.md" "docs/**/*.md" "schema/**/*.md" 2>&1 \
       | grep -v '(unchanged)'

echo "[format-docs] Running markdownlint --fix..."
npx markdownlint-cli2 README.md "docs/*.md" "docs/**/*.md" "schema/**/*.md" --fix

echo "[format-docs] Formatting complete."
