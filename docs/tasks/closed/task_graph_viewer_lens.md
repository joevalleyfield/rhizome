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

Status

- Added a `task_graph` projection that groups templates/instances/capabilities,
  sorts deterministically by id, and plugs into the lens registry alongside
  identity/notebook/task-template views.
- Filters now include node-type hides plus edge-type includes
  (depends_on/enables/instantiates) surfaced through the shared overlay with
  group labels.
- Detail pane emits structured sections: identity, capabilities, dependencies,
  lifecycle, anchors, provenance, and incoming/outgoing edge neighbors; lattice
  metadata is surfaced when present in the task graph payload.
- Help overlay carries lens notes about filter semantics and available sections;
  status bar reflects lens choice.
- Tests added for grouping, filters, and detail rendering using
  `artifacts/task-graph.json`; registry expectations updated and the rhizome_tui
  suite now covers the lens wiring end-to-end.
