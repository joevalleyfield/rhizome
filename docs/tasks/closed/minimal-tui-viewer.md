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

Stood up the smallest interactive UI that rendered a single projection on top of
the BackboneGraph and updated live as events replayed, laying the foundation for
future viewers (interactive, notebook, source-tree).

## Deliverables

- Added the `rhizome_tui/` package with a minimal pane-based viewer.
- Bound an incremental event-log loader to the reducer bus.
- Presented a simple screen layout:
  - Left: projection tree.
  - Right: node detail pane.
  - Bottom: last-event status bar.
- Exposed a projection-pluggable interface:
  - `render_tree(graph) -> TreeModel`
  - `render_detail(node_id, graph) -> str`

## Scope

### 1. Event replay loop

- Loaded the event-log file.
- Rebuilt the BackboneGraph via the reducer.
- Triggered UI refresh on change.

### 2. Universal Projection Identity (v0)

- Implemented `render_tree` and `render_detail` for the identity projection.
- Displayed anchor nodes and attached artifacts.
- Presented markdown detail views as plain text.

### 3. Minimal TUI wrapper

- Hosted the UI with `textual` instead of curses for richer layout support.
- Laid out panes as tree | detail | status.
- Offered keybindings for up/down navigation, expand/collapse, refresh, and
  quit.

## Exit Criteria

- Running `rhizome tui` displayed the identity projection from the live event
  log.
- Editing the log (via porcelain ops / jj commits) reflected in the UI after
  refresh.
- Viewer could be extended with new projections without modifying the TUI core.

## Progress

- Implemented `rhizome_tui` helpers (`render_tree` / `render_detail`) plus
  deterministic tree model tests under `tests/rhizome_tui/test_projection.py`.
- Rebuilt `rhizome_tui/app.py` as a `textual` runner that refreshes on log
  changes, keeps status/detail panes updated, and keeps the CLI wired through
  `rhizome.porcelain.cli`.
- Declared `textual` in `pyproject.toml` so the viewer dependency is installed
  with the package.
