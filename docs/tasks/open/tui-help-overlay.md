# Identity Projection Help Overlay

- Category: Viewer UX / Projection Layer
- Depends on:
  - minimal-tui-viewer.md
  - identity_projection_hardening.md
- Enables:
  - identity_visual_debugger.md

## Goal

Make the TUI self-documenting by surfacing its keybindings when the user presses `?`, ensuring new contributors and infrequent operators can quickly learn how to explore projections, toggle UUIDs, and navigate between panes.

## Deliverables

- Add a help panel or modal that appears when `?` is pressed and hides when dismissing (Esc or `?` again).
- Include summaries for every binding listed in `rhizome_tui/app.py` (`q`, `r`, `p`, `space`, `e`, `c`, `t`, `d`, `u` plus the new help binding).
- Ensure the overlay is layout-friendly (does not obstruct status/detail) and respects the textual theme (bordered, readable).
- Provide a lightweight mechanism to render help content dynamically from the binding list to avoid drift as bindings change.

## Exit Criteria

- `rhizome tui` shows the help overlay when `?` is pressed and closes it cleanly without breaking focus or the refresh loop.
- Status bar continues updating while the overlay is visible, indicating no event loop freeze.
- Help overlay mirrors the current binding descriptions (key + action) and resets the cursor focus to the previous pane when dismissed.

## Notes

- This task is a natural follow-up to identity projection hardening; tie the overlay into the same help/status workflow for new viewers.
