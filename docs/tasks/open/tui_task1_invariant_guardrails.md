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

- Added overlay priority/focus guard (ESC closes overlays in order and restores
  stable focus).
- Added folding toggle test to ensure SPACE only affects visibility and
  preserves selection/structure.
- Added expand/collapse-all test to ensure bulk visibility changes do not affect
  selection or tree identity.
- Testing note: `App.run_test()` is the canonical Textual entrypoint; `Pilot`
  encodes sync. Tests should use `press()`/`pause(None)` and avoid reaching into
  app internals; missing waits belong in pilot, not tests.
- Refactored TUI tests to remove app-internal refresh calls and time sleeps;
  rely on Pilot-driven synchronization.
- Drove edit/apply and expand/collapse flows via bound keys in tests to exercise
  user-visible interactions rather than calling actions directly.
- Current blocker for projection alignment: document view in lobby mode bypasses
  projections and renders from filesystem markdown parsing; bridging to a real
  projection/graph path is required before loosening the guardrails.
- Mitigation in progress: lobby now accepts provider-supplied `LobbyDocument`
  entries (with inline text) so discovery no longer requires filesystem reads;
  projection alignment still pending.
- Guardrail outcomes:
  - ENTER in tree/title now focuses detail at the correct heading without
    creating dummy nodes; ESC/LEFT from title returns to lobby; SPACE only folds.
  - Background refresh is suppressed while editing/viewing documents to avoid
    surprise caret jumps; selection updates respect caret targets.
  - Interaction trace logging (opt-in) is available to reproduce navigation
    surprises when automated checks pass.
- Remaining: document-mode rendering still bypasses projection identity for tree
  structure; need to ensure projection-backed graph/build path so invariants are
  enforced uniformly. Close once projection alignment or an explicit guard is in
  place.

## Dependencies / Enables

- depends_on: invariants doc.
- enables: Task 2 (lobby), Task 3 (reading/folding), Task 4 (palette edits),
  Task 5 (persistence), Task 6 (tutorial trace).
