# TUI Workspace Boundary Refusal

- Category: Enforcement / TUI
- Depends on: `docs/tasks/closed/workspace_root_resolution_primitive.md`
- Enables: (none)

## Motivation

The TUI presents an interactive surface that can suggest or emit events. Without
explicit jurisdiction checks, it can misrepresent authority or allow edits
outside Rhizome control.

## Goal

Ensure the TUI detects the nearest `.rhizome-root` and refuses to emit or accept
canonical edits outside jurisdiction.

## Deliverables

- TUI entrypoints resolve workspace context for the active file or project root.
- Clear refusal state when no root is discoverable (fail closed).
- Tests that validate refusal and allow-within-root behavior.

## Acceptance criteria

- TUI does not emit events outside `.rhizome-root` jurisdiction.
- Refusal behavior is deterministic and covered by tests.
- No new semantics beyond `schema/workspace-root.md`.

## Non-goals

- No new UI/UX flows beyond refusal signaling.
- No projection or porcelain changes.

## Outcome

- Added TUI jurisdiction refusal in `src/rhizome_tui/app.py`.
- Added refusal coverage in `tests/rhizome_tui/test_app.py`.
