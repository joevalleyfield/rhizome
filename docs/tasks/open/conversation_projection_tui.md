# Conversation Projection (TUI)

- Category: UI / Projection Layer
- Depends on:
  - projection_switching.md
  - conversation_projection.md
- Enables:
  - viewer_snapshot_determinism.md

## Goal

Surface the conversation projection inside the Textual viewer so the replayed
event log can be browsed as its canonical message log. The TUI should run the
same projection helpers that the other viewers use while keeping the
projection-specific logic encapsulated inside `src/rhizome_tui/projection.py`.

## Deliverables

- Add a conversation-focused projection class that groups message nodes in
  order, renders a user-friendly label, and hooks into the projection registry.
- Make the detail pane aware of conversation metadata (roles, projection order,
  event origin) when the conversation projection is active.
- Update the TUI integration test to include pressing `p` until the conversation
  projection is shown so we catch regressions early.
- Document the UI/behavior expectations so future reviewers know what to
  test/extend.

## Progress

- Projection registry already includes `conversation` and `notebook`
  projections, and the integration test cycles through each registered label.
- Conversation-specific tree helpers in `src/rhizome_tui/projection.py` group
  nodes under a `Conversation` root and format the message preview.
- The TUI status bar and detail view already refresh when switching projections,
  so the conversation projection shares the same plumbing.

## Next Steps

1. Flesh out the conversation detail renderer so it highlights role, order,
   projection source, and any semantic edges (e.g., next/previous) when
   `render_detail` runs inside the conversation context.
2. Add a small fixture log or snapshot that contains richer conversation
   metadata (roles, annotation edges) and verify it shows correctly in both the
   Identity and Conversation projections.
3. Consider adding Behave coverage or a manual checklist that steps through the
   `p` key and verifies the conversation view text to keep the BDD narrative
   alive.

## Testing

- `python -m pytest tests/rhizome_tui/test_projection.py`
- `python -m pytest tests/rhizome_tui/test_app.py`
