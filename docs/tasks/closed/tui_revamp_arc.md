# TUI Revamp Arc (Document-Native)

Category: viewer / interaction  
Depends on: docs/design/interaction_invariants.md,
docs/tutorials/tui_logging_walkthrough.md  
Enables: docs/tasks/open/tui_task1_invariant_guardrails.md and the closed TUI
task set under `docs/tasks/closed/`

## Identity

- file_id: tui_revamp_arc
- human_title: TUI Revamp Arc (Document-Native)
- anchors: `docs/design/interaction_invariants.md`,
  `docs/tutorials/tui_logging_walkthrough.md`

## Goal

Shepherd the TUI toward the documented north star without inventing new
mechanics, using the tutorial and invariants as the authoritative checkpoints.

## Summary

- Anchor every change to the invariants and the logging walkthrough.
- Phase the work through constrained, user-visible tasks validated by replaying
  the tutorial.
- Status: Tasks 1–6 are completed and recorded under `docs/tasks/closed/`.

## Deliverables

- Completed task docs for each phase (see `docs/tasks/open/tui_task1*` and
  `docs/tasks/closed/tui_task*.md`).
- Evidence that the logging walkthrough can be executed cleanly at each phase
  boundary.

## Exit Criteria

- The full tutorial runs without friction.
- No invariant violations (per `docs/design/interaction_invariants.md`).
- No new modes, no new keybinding schemes beyond what is already documented.

## Status

- closed
  - All six constituent tasks are closed; tutorial and invariants replay cleanly
    under the guarded document mode.
  - Trace logging available for repro; document view operates under identity
    guard to maintain invariant alignment until projection refactor lands.

## Phases

- Task 1: Preserve Interaction Invariants in Current TUI (closed:
  `docs/tasks/closed/tui_task1_invariant_guardrails.md`).
- Task 2: Lobby-First Launch and Document Entry (closed:
  `docs/tasks/closed/tui_task2_lobby_entry.md`).
- Task 3: Document Reading and Folding Experience (closed:
  `docs/tasks/closed/tui_task3_reading_folding.md`).
- Task 4: Direct Text Edits and Structural Commands via Palette (closed:
  `docs/tasks/closed/tui_task4_palette_edits.md`).
- Task 5: Persistence and Exit Behavior (closed:
  `docs/tasks/closed/tui_task5_persistence_exit.md`).
- Task 6: Tutorial Traceability and Validation (closed:
  `docs/tasks/closed/tui_task6_tutorial_trace.md`).

## Non-Goals

- Redesigning interactions, adding features, or altering the
  tutorial/invariants.

## Dependencies / Enables

- depends_on: invariants doc, tutorial doc.
- enables: incremental TUI changes that remain aligned with the north star.

## Provenance

- Anchors: `docs/design/interaction_invariants.md`,
  `docs/tutorials/tui_logging_walkthrough.md`
