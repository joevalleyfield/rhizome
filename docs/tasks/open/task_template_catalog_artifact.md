# Task Template Catalog Artifact

Category: Projection Output / Artifacts Depends on: task-template-projection.md
Enables: CI drift checks, Codex ingestion, external tooling

Goal Formalize `artifacts/task-template-catalog.json` as a versioned projection
artifact with a stable schema so agents can consume deterministic catalog
exports.

Deliverables

- Define `schema/task_template_catalog.yaml` that records schema version,
  registry metadata, and deterministic template listings.
- Update the CLI or projection pipeline to emit the catalog with version
  metadata.
- Add regression tests that prevent accidental drift and enforce schema
  validation.

Exit Criteria The catalog artifact is schema-validated, versioned, and stable
across runs.

Progress

- Drafted `schema/task_template_catalog.yaml` to capture the catalog envelope,
  template summaries, and determinism requirements described in this task.
- Extended `rhizome.tools.task_templates` so the catalog CLI emits the versioned
  projection (`schema_version: task_template_catalog:v0`) with identity,
  capability, and dependency summaries, keeping
  `artifacts/task-template-catalog.json` aligned with the schema contract.
