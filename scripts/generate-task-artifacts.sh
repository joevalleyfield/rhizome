#!/usr/bin/env bash
set -euo pipefail

# Regenerates the curated task-template catalog and the task-graph projection.
# This helper is intentionally separate from ci-local.sh so the CI flow remains
# read-only while the artifact outputs stay reproducible when rerun.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

TASK_TEMPLATES_ROOT="${TASK_TEMPLATES_ROOT:-tests/data/task_examples}"
TASK_INSTANCES_ROOT="${TASK_INSTANCES_ROOT:-tmp/ci-task-instances}"

mkdir -p artifacts

echo "[generate-task-artifacts] Generating task template catalog (root=${TASK_TEMPLATES_ROOT})..."
python -m rhizome.tools.task_templates \
  --root "${TASK_TEMPLATES_ROOT}" \
  --format json \
  --out artifacts/task-template-catalog.json

echo "[generate-task-artifacts] Generating task graph artifact..."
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

echo "[generate-task-artifacts] Artifact generation complete."
