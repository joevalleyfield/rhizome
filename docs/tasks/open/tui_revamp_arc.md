# TUI Revamp Arc (Document-Native)

Category: viewer / interaction  
Depends on: docs/design/interaction_invariants.md,
docs/tutorials/tui_logging_walkthrough.md  
Enables: docs/tasks/open/tui_task1_invariant_guardrails.md →
docs/tasks/open/tui_task6_tutorial_trace.md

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
- Phase the work through constrained, user-visible tasks that can be validated
  by replaying the tutorial.

## Deliverables

- Completed task docs for each phase (see `docs/tasks/open/tui_task*.md`).
- Evidence that the logging walkthrough can be executed cleanly at each phase
  boundary.

## Exit Criteria

- The full tutorial runs without friction.
- No invariant violations (per `docs/design/interaction_invariants.md`).
- No new modes, no new keybinding schemes beyond what is already documented.

## Phases

- Task 1: Preserve Interaction Invariants in Current TUI.
- Task 2: Lobby-First Launch and Document Entry.
- Task 3: Document Reading and Folding Experience.
- Task 4: Direct Text Edits and Structural Commands via Palette.
- Task 5: Persistence and Exit Behavior.
- Task 6: Tutorial Traceability and Validation.

## Non-Goals

- Redesigning interactions, adding features, or altering the
  tutorial/invariants.

## Dependencies / Enables

- depends_on: invariants doc, tutorial doc.
- enables: incremental TUI changes that remain aligned with the north star.

## Provenance

- Anchors: `docs/design/interaction_invariants.md`,
  `docs/tutorials/tui_logging_walkthrough.md`
