#!/usr/bin/env bash
set -euo pipefail

# Regenerates the curated task-template catalog and the task-graph projection.
# This helper is intentionally separate from ci-local.sh so the CI flow remains
# read-only while the artifact outputs stay reproducible when rerun.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

TASK_TEMPLATES_ROOT="${TASK_TEMPLATES_ROOT:-docs/tasks}"
TASK_INSTANCES_ROOT="${TASK_INSTANCES_ROOT:-tmp/task-instances}"
TASK_CATALOG_OUT="${TASK_CATALOG_OUT:-artifacts/task-template-catalog.json}"
TASK_GRAPH_OUT="${TASK_GRAPH_OUT:-artifacts/task-graph.json}"
PROVENANCE_SOURCE="${PROVENANCE_SOURCE:-ci}"
GENERATED_AT="${GENERATED_AT:-$(date -u +%Y-%m-%dT%H:%M:%SZ)}"

mkdir -p artifacts

echo "[generate-task-artifacts] Generating task template catalog (root=${TASK_TEMPLATES_ROOT})..."
python -m rhizome.tools.task_templates \
  --root "${TASK_TEMPLATES_ROOT}" \
  --repo-root . \
  --format json \
  --generated-at "${GENERATED_AT}" \
  --provenance-source "${PROVENANCE_SOURCE}" \
  --out "${TASK_CATALOG_OUT}"

echo "[generate-task-artifacts] Generating task graph artifact..."
if [ "${TASK_INSTANCES_ROOT}" = "tmp/task-instances" ] || [[ "${TASK_INSTANCES_ROOT}" == tmp/* ]]; then
  rm -rf "${TASK_INSTANCES_ROOT}"
fi
mkdir -p "${TASK_INSTANCES_ROOT}"
python -m rhizome.task_instance_generator \
  --templates-root "${TASK_TEMPLATES_ROOT}" \
  --instances-root "${TASK_INSTANCES_ROOT}" \
  --repo-root . \
  --generated-at "${GENERATED_AT}" \
  --assigned-to "ci"
python -m rhizome.tools.task_graph \
  --templates-root "${TASK_TEMPLATES_ROOT}/templates" \
  --tasks-root "${TASK_INSTANCES_ROOT}" \
  --repo-root . \
  --generated-at "${GENERATED_AT}" \
  --provenance-source "${PROVENANCE_SOURCE}" \
  --out "${TASK_GRAPH_OUT}"

echo "[generate-task-artifacts] Artifact generation complete."
