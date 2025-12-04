# Projection Switching (TUI)

- Category: UI / Projection Layer
- Depends on:
  - minimal_tui_viewer.md
  - universal_projection_identity.md
- Enables:
  - conversation_projection_tui.md
  - node_list_projection.md

## Goal

Enable the Textual TUI to switch between multiple projections using a small,
stable plugin boundary. Establish the interface that projection modules must
implement and wire the selection mechanism into the app.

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
