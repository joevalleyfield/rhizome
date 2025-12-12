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
TASK_REAL_CATALOG="${TASK_REAL_CATALOG:-artifacts/task-template-catalog.real.json}"
TASK_REAL_GRAPH="${TASK_REAL_GRAPH:-artifacts/task-graph.real.json}"
TASK_REAL_INSTANCES="${TASK_REAL_INSTANCES:-tmp/real-task-instances}"

echo "[ci-local] Running pytest..."
python -m pytest

echo "[ci-local] Running behave..."
behave

echo "[ci-local] Running markdownlint..."
npx markdownlint-cli2 README.md "docs/*.md" "docs/**/*.md" "schema/**/*.md"

echo "[ci-local] Running identity debugger (strict)..."
python -m rhizome.tools.identity_debugger --strict

echo "[ci-local] Generating real task artifacts (ignored) for strict identity check..."
rm -rf "${TASK_REAL_INSTANCES}"
mkdir -p artifacts
python -m rhizome.tools.task_templates \
  --root docs/tasks \
  --repo-root . \
  --generated-at "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --catalog-version ci-real \
  --provenance-source ci-local \
  --out "${TASK_REAL_CATALOG}"
python -m rhizome.task_instance_generator \
  --templates-root docs/tasks \
  --instances-root "${TASK_REAL_INSTANCES}" \
  --repo-root . \
  --generated-at "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --assigned-to ci-local
python -m rhizome.tools.task_graph \
  --templates-root docs/tasks/templates \
  --tasks-root "${TASK_REAL_INSTANCES}" \
  --repo-root . \
  --generated-at "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --provenance-source ci-local \
  --out "${TASK_REAL_GRAPH}"
python -m rhizome.tools.identity_debugger \
  --catalog "${TASK_REAL_CATALOG}" \
  --graph "${TASK_REAL_GRAPH}" \
  --tasks-root "${TASK_REAL_INSTANCES}" \
  --strict

echo "[ci-local] All checks passed."

echo "[ci-local] Artifact generation moved to scripts/generate-task-artifacts.sh"
