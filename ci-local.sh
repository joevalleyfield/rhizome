#!/usr/bin/env bash
set -euo pipefail

# Lightweight local CI entry point.
#
# Runs the core checks that should stay green before pushing plus a small task
# projection pipeline that operates on a curated example set instead of the full
# docs/tasks corpus. Override `TASK_TEMPLATES_ROOT` and `TASK_INSTANCES_ROOT` to
# point at your real catalog when you need to reproject the actual tasks.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${ROOT_DIR}"

TASK_TEMPLATES_ROOT="${TASK_TEMPLATES_ROOT:-tests/data/task_examples}"
TASK_INSTANCES_ROOT="${TASK_INSTANCES_ROOT:-tmp/ci-task-instances}"

echo "[ci-local] Running pytest..."
python -m pytest

echo "[ci-local] Running behave..."
behave

echo "[ci-local] Running markdownlint..."
npx markdownlint-cli2 README.md "docs/**/*.md" "schema/**/*.md"

echo "[ci-local] Generating task template catalog (root=${TASK_TEMPLATES_ROOT})..."
mkdir -p artifacts
python -m rhizome.tools.task_templates \
  --root "${TASK_TEMPLATES_ROOT}" \
  --format json \
  --out artifacts/task-template-catalog.json

echo "[ci-local] Generating task graph artifact..."
if [ "${TASK_INSTANCES_ROOT}" = "tmp/ci-task-instances" ]; then
  rm -rf "${TASK_INSTANCES_ROOT}"
fi
mkdir -p "${TASK_INSTANCES_ROOT}"
python -m rhizome.task_instance_generator \
  --templates-root "${TASK_TEMPLATES_ROOT}" \
  --instances-root "${TASK_INSTANCES_ROOT}" \
  --generated-at "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --assigned-to "ci"
python -m rhizome.tools.task_graph \
  --templates-root "${TASK_TEMPLATES_ROOT}" \
  --instances-root "${TASK_INSTANCES_ROOT}" \
  --provenance-source "ci" \
  --out artifacts/task-graph.json

echo "[ci-local] All checks passed."
