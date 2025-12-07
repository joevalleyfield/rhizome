#!/usr/bin/env bash
set -euo pipefail

# Lightweight local CI entry point.
#
# This script runs the core checks that should stay green before pushing:
#
# - Python tests (pytest)
# - Behave BDD scenarios
# - Markdown linting for key docs and schemas

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cd "${ROOT_DIR}"

echo "[ci-local] Running pytest..."
python -m pytest

echo "[ci-local] Running behave..."
behave

echo "[ci-local] Running markdownlint..."
npx markdownlint-cli2 README.md "docs/**/*.md" "schema/**/*.md"

echo "[ci-local] Generating task template catalog..."
mkdir -p artifacts
python -m rhizome.tools.task_templates --format json --out artifacts/task-template-catalog.json
echo "[ci-local] Generating task graph artifact..."
python -m rhizome.tools.task_graph --out artifacts/task-graph.json

echo "[ci-local] All checks passed."
