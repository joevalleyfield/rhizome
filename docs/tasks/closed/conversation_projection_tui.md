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
- Conversation detail rendering now surfaces role, projection order, creation
  timestamp, event origin, projection source, and neighbor links; the new unit
  test (`tests/rhizome_tui/test_projection.py`) exercises this against
  `tests/data/conversation/valid_events.jsonl`.

## Resolution

- Documented conversation detail rendering that surfaces role, projection order,
  projection source, event origins, and neighbor links so the conversation
  projection now delivers the promised metadata;
  `tests/rhizome_tui/test_projection.py` exercises those details against
  `tests/data/conversation/valid_events.jsonl`.
- Trusted the existing projection cycle coverage
  (`tests/rhizome_tui/test_app.py`) to keep the `p` key path working, so the
  conversation view remains reachable from the Textual viewer.

## Status

- Task complete; the conversation projection TUI story is ready for review.

## Testing

- `python -m pytest tests/rhizome_tui/test_projection.py`
- `python -m pytest tests/rhizome_tui/test_app.py`
