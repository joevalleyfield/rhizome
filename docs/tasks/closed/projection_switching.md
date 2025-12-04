# Projection Switching (TUI)

- Category: UI / Projection Layer
- Depends on:
  - minimal_tui_viewer.md
  - universal_projection_identity.md
- Enables:
  - conversation_projection_tui.md
  - node_list_projection.md

## Goal

Enabled the Textual TUI to switch between multiple projections using a small,
stable plugin boundary. Established the interface that projection modules must
implement and wired the selection mechanism into the app.

## Deliverables

- Projection interface:
  - `render_tree(graph) -> TreeData`
  - `render_detail(node_id, graph) -> str`
- Registry mapping projection names → classes.
- UI affordance to switch projections (selector popup or key cycling).
- Full refresh of tree/detail panes when projection changes.
- Tests validating projection switching updates the view as expected.

## Exit Criteria

- `identity` and `node_list` projections are selectable at runtime.
- The TUI re-renders cleanly when switching.
- No coupling between app logic and projection internals.

## Progress

- Added a pluggable `Projection` interface plus `ProjectionRegistry` in
  `src/rhizome_tui/projection.py`, alongside the `identity` and new `node_list`
  implementations so the view logic is isolated.
- Updated `RhizomeTuiApp` to source tree/detail data from the registry, expose a
  `p` binding for cycling projections, and surface the active projection in the
  status bar (see `src/rhizome_tui/app.py`).
- Coverage for the new behavior was added to
  `tests/rhizome_tui/test_projection.py`, ensuring the registry exposes both
  lanes and the node list orders entries deterministically.
- Added `tests/rhizome_tui/test_app.py` which drives `RhizomeTuiApp` via
  `textual.app.App.run_test()` to ensure the `p` binding switches projections
  and the status bar updates.
- Extended the projection registry with `conversation` and `notebook` views,
  added tree-focused tests for each new projection, and ensured the TUI test
  cycles through every registered projection label.

## Testing

- `python -m pytest tests/rhizome_tui/test_projection.py`
- `python -m pytest tests/rhizome_tui/test_app.py`
