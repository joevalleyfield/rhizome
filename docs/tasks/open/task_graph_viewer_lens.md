# Task Graph Viewer Lens

Category: Viewer Lens Depends on: viewer_substrate.md, task_graph_projection.md
Supersedes: interactive_viewer.md Enables: contributor discovery, task planning,
capability enrichment

Goal Implement the task-graph lens atop the viewer substrate. Use the shared
navigation/filter/detail contracts to render templates, instances, and
capabilities from the task-graph artifact without duplicating substrate logic.

Deliverables

- Lens registration that mounts the task-graph schema onto the substrate (nodes,
  edges, metadata) with deterministic sort (lexical id or topo if provided).
- Filters: node-type (template/capability/instance) and edge-type (`depends_on`,
  `enables`, `instantiates`) toggles wired through the substrate filter
  plumbing.
- Detail pane: identity, dependencies/enables, lifecycle, anchors, provenance,
  and schema versions rendered via the shared detail contract.
- Optional lattice enrichment: when a capability lattice artifact is provided,
  surface capability metadata without duplicating nodes.
- Tests: fixture-driven snapshot load using `artifacts/task-graph.json` samples;
  assertions on filter behavior, detail rendering, and stable ordering using the
  substrate test harness.

Exit Criteria From the substrate entry point, a user can select the task-graph
lens and interactively explore templates/capabilities/instances with filters and
detail panes; lattice data enriches capabilities when present.

Progress

- TUI already reads task-graph snapshots and shows node/edge details; it needs
  to be refactored to consume the substrate contracts once they exist.\*\*\*
