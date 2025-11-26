# Notebook Semantics (v0.9) – Task

## Goal
Land the notebook semantics contract from `docs/notebook_semantics.md` with supporting schema updates and adapter hooks so v0.9 work can proceed without ambiguity.

## Scope
- Define/commit cell event schema (create/update/delete/execute) under `schema/` with payload shapes for source, language, metadata, outputs.
- Project cell events into reducer: represent cells as annotation/instance nodes; ensure deterministic ordering via existing helpers.
- Extend viewer surface if needed (nodes/edges lenses or `cells` view) to expose cell state in text/DOT/JSON.
- Align snapshot/viewer surfaces for notebook fast-open (JSON path, bundle rendering).

## Out of scope (follow-ups)
- Snapshot diffing.
- Full notebook UI/adapter implementation.
- Provenance/annotation edge semantics beyond what is required to surface cell executions.

## Acceptance checks
- Schema doc + reducer changes reviewed and consistent with `docs/notebook_semantics.md`.
- Tests: pytest coverage for cell event projection + golden viewer outputs; behave if a higher-level flow is added.
- CLI: viewer/snapshot support rendering cell state deterministically (text/DOT/JSON).
- Status/roadmap updated to reflect delivered pieces and remaining notebook tasks.
