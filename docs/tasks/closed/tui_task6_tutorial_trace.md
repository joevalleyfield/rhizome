# Task 6: Tutorial Traceability and Validation

Category: viewer / interaction  
Depends on: docs/tasks/closed/tui_task5_persistence_exit.md  
Enables: release confidence

## Identity

- file_id: tui_task6_tutorial_trace
- human_title: TUI Tutorial Traceability
- anchors: `docs/tutorials/tui_logging_walkthrough.md`,
  `docs/design/interaction_invariants.md`

## Goal

Make `docs/tutorials/tui_logging_walkthrough.md` executable as a validation
checklist for the entire TUI revamp arc.

## In-Scope

- Map each tutorial step to observable behaviors or tests.
- Confirm invariants remain true throughout the walkthrough.

## Non-Goals

- Altering the tutorial content; adding speculative flows; changing keybindings.

## Acceptance

- Each section of the tutorial can be mentally or manually replayed without
  deviation; gaps are tracked as defects against earlier tasks.
- Invariants hold at every step; no new modes or interaction metaphors appear.

## Decomposition

- Map tutorial steps to checks or automated probes where feasible.
- Record any deviations as issues tied back to Tasks 1–5.
- Re-run full tutorial after each phase lands to maintain alignment.
- Add an executable pilot scenario that walks the tutorial end-to-end (launch →
  lobby select → read/fold → rename/promote/move via palette → keep reading →
  return to lobby → reopen) using `docs/examples/logging_overview.md`.
- Keep invariants visible in the test assertions (single cursor, explicit
  structural commands, persistence on intent stabilization).

## Progress

- Added end-to-end coverage in
  `tests/rhizome_tui/test_app.py::test_walkthrough_keep_reading_after_structure_fix`
  to mirror the tutorial: rename heading inline, palette promote/move, keep
  reading, return to lobby, and reopen with edits intact.
- Palette and folding tests already cover the supporting steps (open, read,
  fold, palette ESC) to replay the walkthrough without friction.
- Walkthrough pilot now launches from lobby discovery using the example doc as a
  discovered source, keeping the trace aligned with the lobby-first tutorial
  steps.

## Dependencies / Enables

- depends_on: Task 5.
- enables: release confidence that the north-star UX is met.
