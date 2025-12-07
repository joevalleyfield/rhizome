# Task Graph Projection

Category: Knowledge Navigation / Graph Layer Depends on:
task_dependency_edges.md, task_instance_projection.md Enables: navigation UI,
consistency analysis, contributor onboarding

Goal Construct the unified graph where templates and task instances coexist with
typed edges so contributors can explore chains, completion status, and planning
surfaces.

Deliverables

- Design a graph projection schema that defines nodes (templates, instances) and
  typed edges (depends_on, enables, implements, instantiates).
- Ensure template and instance nodes carry the canonical template summaries
  (`schema/task_template_catalog.yaml`) so the graph surface can render
  capabilities, dependencies, and anchors without re-ingesting the full
  template.
- Update tooling (e.g., TUI viewer) to surface the graph and its metadata.
- Add tests that cover representative subgraphs and ensure determinism across
  projections.

Exit Criteria Navigation is possible through the graph: templates, instances,
and their dependencies appear consistently.

Progress

- Drafted `schema/task_graph.yaml` to codify the node/edge envelope, typed
  relationships, and provenance that this projection must emit so downstream
  viewers and evaluators can consume a deterministic graph.
- Built `rhizome.task_graph_projection` plus regression tests that take the
  catalog-style template summaries and TaskInstance records, emit schema-aligned
  nodes for templates, capabilities, and instances, and verify the enables,
  depends_on, and instantiates edges read back correctly before wiring the TUI.
- Added `rhizome.tools.task_graph` and CI plumbing so `ci-local` now writes
  `artifacts/task-graph.json`, keeping the graph artifact aligned with the
  schema and making the projection consumable by downstream tooling.
- Extended `rhizome.tools.viewer` to import the projection artifact by
  materializing its nodes/edges into a lightweight `BackboneGraph`, letting
  `scripts/demos/task-demo` inspect `artifacts/task-graph.json` immediately
  after generation.
- Added a curated sample catalog under `tests/data/task_examples` (shared with
  the test fixtures) and teach `ci-local.sh` how to recreate the projection from
  that set so the projection machinery can stay small while the real task docs
  evolve separately.
- Routed the CLI/TUI viewer surfaces directly to `artifacts/task-graph.json`, introducing a reusable snapshot loader and letting `rhizome tui --snapshot` replay the graph with instant detail refreshes on every cursor move so the navigation surface now validates the projection output end-to-end.
