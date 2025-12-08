Category: Viewer / Navigation Surface

Goal Deliver an interactive task navigator (TUI first) that lets contributors browse templates, capabilities, and instances from projection artifacts without needing to regenerate them. Emphasize responsiveness, keyboard ergonomics, and contextual detail panes so it can serve as the default onboarding surface.

Depends on: task_graph_projection.md, task_template_capability_lattice.md
Enables: contributor discovery, task planning, capability coverage analysis

Deliverables

- Snapshot-first viewer mode that loads `artifacts/task-graph.json` (and optionally the capability lattice) without rebuilding projections.
- Navigation affordances:
  - Keyboard navigation across nodes/edges (e.g., templates ↔ capabilities ↔ instances) with clear focus states.
  - Detail pane showing identity, dependencies/enables, lifecycle, anchors, and provenance for the focused node.
  - Filters/toggles for node types (template/capability/instance) and edge types (`depends_on`, `enables`, `instantiates`).
- Deterministic sorting and stable cursor behavior so repeated loads show the same traversal order.
- Smoke/regression tests for snapshot loading, navigation primitives, and detail rendering (fixture-driven; no live graph mutations).

Exit Criteria A contributor can run a single command (e.g., `python -m rhizome.tools.viewer task --snapshot artifacts/task-graph.json`) to interactively explore the task graph with filters and detail panes, without regenerating artifacts.

Progress

- TUI can already load `artifacts/task-graph.json` via the snapshot loader and replay node/edge details on cursor move; capability lattice support and navigation affordances remain to be specified and hardened.
