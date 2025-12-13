# Task 5: Persistence and Exit Behavior

Category: viewer / interaction  
Depends on: docs/tasks/closed/tui_task4_palette_edits.md  
Enables: docs/tasks/closed/tui_task6_tutorial_trace.md

## Identity

- file_id: tui_task5_persistence_exit
- human_title: TUI Persistence and Exit
- anchors: `docs/tutorials/tui_logging_walkthrough.md` (Keep Reading),
  `docs/design/interaction_invariants.md`

## Goal

Align persistence with the invariants and tutorial: edits coalesce when intent
stabilizes; no explicit save/apply while editing the document surface.

## In-Scope

- Persistence on structural command completion or when leaving/defocusing the
  active node.
- Lobby reflects updated document when returning.

## Non-Goals

- Adding save prompts, per-keypress persistence, or new status overlays.

## Acceptance

- Tutorial steps show edits present after structural actions and when backing
  out to the lobby; no explicit save step; ESC never reverts committed edits.
- Invariants hold: semantic events only, no per-keypress persistence,
  persistence on intent stabilization.

## Decomposition

- Ensure structural commands commit their effects without extra apply/save.
- Confirm persistence triggers when leaving/defocusing the active node.
- Verify ESC only dismisses transient UI; does not revert committed edits.
- Replay tutorial exit to see updated document reflected in lobby.

## Progress

- Added palette return-to-lobby command that caches document edits and restores
  them on re-entry; Pilot coverage verifies edited headings persist across a
  lobby round-trip.
- Structural palette commands persist text before executing, keeping heading
  cues and document content aligned.
- Structural commands now stabilize state (no pending flag) after rebuild; tests
  assert moves keep structure intact and settled.
- Added end-to-end pilot flow for rename → promote → move → keep reading → lobby
  return to mirror the tutorial exit/persistence path.

## Dependencies / Enables

- depends_on: Task 4.
- enables: Task 6 (tutorial trace).
