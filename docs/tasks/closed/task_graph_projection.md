# Task Graph Projection

## Summary

- Designed `schema/task_graph.yaml` to define deterministic nodes (templates,
  capabilities, instances) and typed edges (`depends_on`, `enables`,
  `instantiates`, `implements`) with provenance.
- Built `rhizome.task_graph_projection` and regression tests that ingest
  catalog-style template summaries plus TaskInstance records and emit
  schema-aligned nodes/edges.
- Added `rhizome.tools.task_graph`, CI wiring, and fixtures so `ci-local` writes
  `artifacts/task-graph.json` from curated samples.
- Extended `rhizome.tools.viewer` and `scripts/demos/task-demo` to load the
  projection snapshot into a lightweight BackboneGraph and drive the TUI/CLI
  surfaces.
- Routed `rhizome tui --snapshot` through the artifact loader for instant
  refreshes and end-to-end validation of the projection output.

## Outcome

- Navigation now flows through a unified, deterministic task graph artifact
  consumed by CLI/TUI viewers and CI, keeping template/instance relationships
  explorable and stable.
