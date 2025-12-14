# Task 1: Preserve Interaction Invariants in Current TUI

Category: viewer / interaction  
Depends on: docs/design/interaction_invariants.md  
Enables: (delivered) docs/tasks/closed/tui_task2_lobby_entry.md,
docs/tasks/closed/tui_task3_reading_folding.md,
docs/tasks/closed/tui_task4_palette_edits.md,
docs/tasks/closed/tui_task5_persistence_exit.md,
docs/tasks/closed/tui_task6_tutorial_trace.md

## Identity

- file_id: tui_task1_invariant_guardrails
- human_title: TUI Invariant Guardrails
- anchors: `docs/design/interaction_invariants.md`,
  `docs/tutorials/tui_logging_walkthrough.md`

## Goal

Audit and align the existing TUI so no behavior violates the interaction
invariants before further changes land.

## In-Scope

- Identify and gate behaviors that conflict with: single cursor, explicit
  structure changes, command-palette discovery, ENTER/SPACE/ESC semantics, and
  persistence timing.
- Remove or neutralize latent mode-like states.

## Non-Goals

- Adding new features, overlays, or keybinding schemes.
- Changing the tutorial or inventing new mechanics.

## Acceptance

- Mentally replaying `docs/tutorials/tui_logging_walkthrough.md` finds no
  invariant conflicts.
- ESC only dismisses transient UI; SPACE never commits structure; navigation
  never alters structure.
- No persistent modes remain; structure changes are explicit commands.

## Decomposition

- Inventory current behaviors against each invariant; note violations.
- Add guards or remove flows that imply mode state or structural side effects.
- Verify ENTER/SPACE/ESC semantics in practice (or via focused tests).
- Re-run the tutorial mentally to confirm invariants hold end-to-end.

## Progress

- closed
  - Added overlay priority/focus guard; ESC closes overlays in order and
    restores stable focus.
  - ENTER/ESC/SPACE behavior aligned: title/tree enter focuses detail without
    dummy nodes; ESC/LEFT from title returns to lobby; SPACE only folds.
  - Background refresh suppressed in document mode; caret/selection remain
    stable with detail targets; trace logging available for repro.
  - Document mode now runs under an explicit identity projection guard (forced
    identity, guarded flag, graph built from heading tree); projection cycling
    disabled in doc view to avoid invariant drift.

## Dependencies / Enables

- depends_on: invariants doc.
- enables: Task 2 (lobby), Task 3 (reading/folding), Task 4 (palette edits),
  Task 5 (persistence), Task 6 (tutorial trace).
