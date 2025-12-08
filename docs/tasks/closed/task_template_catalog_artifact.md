# Task Template Catalog Artifact

## Summary

- Defined `schema/task_template_catalog.yaml` to version the catalog envelope,
  template summaries, and determinism requirements.
- Extended `rhizome.tools.task_templates` so the catalog CLI emits the versioned
  projection (`schema_version: task_template_catalog:v0`) with identity,
  capability, and dependency summaries aligned to the schema contract.
- Wired `artifacts/task-template-catalog.json` into the projection pipeline so
  CI and downstream tools can consume a stable export.

## Outcome

- The task-template catalog now ships as a schema-validated, versioned artifact
  with deterministic contents suitable for CI drift checks and external
  ingestion.
