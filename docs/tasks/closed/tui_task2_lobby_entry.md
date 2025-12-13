# Task 2: Lobby-First Launch and Document Entry

Category: viewer / interaction  
Depends on: docs/tasks/open/tui_task1_invariant_guardrails.md  
Enables: docs/tasks/closed/tui_task3_reading_folding.md,
docs/tasks/closed/tui_task4_palette_edits.md,
docs/tasks/closed/tui_task5_persistence_exit.md,
docs/tasks/closed/tui_task6_tutorial_trace.md

## Identity

- file_id: tui_task2_lobby_entry
- human_title: TUI Lobby-First Entry
- anchors: `docs/tutorials/tui_logging_walkthrough.md` (Launch/Open),
  `docs/design/interaction_invariants.md`

## Goal

Ensure launching `rhizome` with no arguments lands in a lobby that opens
document projections exactly as described in the tutorial.

## In-Scope

- Lobby list clarity; cursor navigation that does not alter state.
- ENTER opens `Logging Overview` to the title with the cursor in text.
- Optional structure cues (outline/folding) reflect the active section without
  extra selection.

## Non-Goals

- Adding lobby features (sorting/filtering), redesigning structure cues, or
  changing keybindings.

## Acceptance

- “Launch into the Lobby” and “Open the Document” steps in
  `docs/tutorials/tui_logging_walkthrough.md` run without friction.
- Invariants hold: single cursor, no modes, navigation is non-destructive.
- Lobby entries are derived from discoverable workspace documents (currently
  `docs/examples/*.md`) and open cleanly.

## Decomposition

- Validate lobby opens on `rhizome` with no args and shows `Logging Overview`.
- Ensure lobby navigation is inert (no structural or selection side effects).
- Confirm ENTER opens the document with cursor at title; optional cues track
  active section.
- Dry-run tutorial steps 1–2 to confirm flow and invariants.

## Progress

- Implemented minimal lobby-first launch: default run shows a workspace lobby
  entry for Logging Overview and ENTER opens it.
- Added Pilot tests exercising lobby listing and ENTER-to-open behavior (now
  passing).
- Lobby entries now derive from discovered markdown documents (defaulting to
  `docs/examples/*.md`); tests cover opening a discovered doc via the lobby.

## Dependencies / Enables

- depends_on: Task 1.
- enables: Task 3 (reading/folding), Task 4 (palette edits), Task 5
  (persistence), Task 6 (tutorial trace).
