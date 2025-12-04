# Minimal Projection-Aware TUI Viewer

- Category: UI / Projection Layer
- Depends on:
  - universal_projection_identity.md
  - backbone_graph.md
  - event_schema_v0.md
  - reducer_invariant_enforcement.md
- Enables:
  - interactive_viewer.md
  - projection_switching.md
  - identity_visual_debugger.md

## Goal

Stand up the smallest interactive UI that renders a single projection on top of
the BackboneGraph and updates live as events replay. This forms the foundation
for all future viewers (interactive, notebook, source-tree).

## Deliverables

- `rhizome_tui/` package with a minimal pane-based viewer.
- Incremental event-log loader bound to the reducer bus.
- A simple screen layout:
  - Left: projection tree.
  - Right: node detail pane.
  - Bottom: last-event status bar.
- Projection-pluggable interface:
  - `render_tree(graph) -> TreeModel`
  - `render_detail(node_id, graph) -> str`

## Scope

### 1. Event replay loop

- Load event-log file.
- Rebuild BackboneGraph via reducer.
- Trigger UI refresh on change.

### 2. Universal Projection Identity (v0)

- Implement `render_tree` and `render_detail` for identity projection.
- Show anchor nodes and attached artifacts.
- Markdown detail view is plain text for now.

### 3. Minimal TUI wrapper

- Use `textual` or curses.
- Pane layout: tree | detail | status.
- Keybindings: up/down, expand/collapse, quit.

## Exit Criteria

- Running `rhizome tui` displays the identity projection from the live event
  log.
- Editing the log (via porcelain ops / jj commits) reflects in the UI after
  refresh.
- Viewer can be extended with new projections without modifying the TUI core.
