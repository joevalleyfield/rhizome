# Task 4: Direct Text Edits and Structural Commands via Palette

Category: viewer / interaction  
Depends on: docs/tasks/closed/tui_task3_reading_folding.md  
Enables: docs/tasks/closed/tui_task5_persistence_exit.md,
docs/tasks/closed/tui_task6_tutorial_trace.md

## Identity

- file_id: tui_task4_palette_edits
- human_title: TUI Palette Edits
- anchors: `docs/tutorials/tui_logging_walkthrough.md` (Fix the Structure
  Calmly), `docs/design/interaction_invariants.md`

## Goal

Support the tutorial’s edit flow: rename heading text and apply structural
transforms explicitly through the palette, preserving subtrees.

## In-Scope

- Inline text edits that do not alter structure.
- Palette commands for promote/demote/move scoped to the active node, with
  subtree preservation.

## Non-Goals

- New structural operations beyond those needed for the tutorial; keybinding
  redesign; per-keystroke persistence.

## Acceptance

- “Fix the Structure Calmly” in `docs/tutorials/tui_logging_walkthrough.md` runs
  end-to-end: cursor in heading, rename works, palette promote to H2 works,
  palette move after “Current Architecture” works, subtree preserved, no extra
  confirmations.
- Invariants hold: single cursor in text; structure changes are explicit
  commands; no mode shifts.

## Decomposition

- Ensure inline text edits affect text only (no structure changes).
- Verify palette opens contextually and offers promote/move actions scoped to
  active node.
- Confirm promote preserves subtree and adjusts heading level correctly.
- Confirm move places section after “Current Architecture” without extra
  apply/confirm.
- Replay tutorial edit sequence to validate flow and invariants.

## Progress

- Document palette commands implemented with Pilot coverage for promote/move
  flows; palette digits execute while visible and ESC closes.
- Document view allows direct text edits; focusing back to the tree persists the
  text, rebuilds heading cues, and keeps detail content intact. Pilot coverage
  exercises heading rename and palette structural actions.
- Palette commands now persist any in-progress detail edits before executing;
  added Pilot coverage for palette escape focus and move/preserve content.
- Palette move command keeps subsections intact when reordering; Pilot coverage
  checks subsection presence after move.
- Palette ESC verified to leave state settled (pending flag false) while closing
  the overlay.

## Status

Closed: palette-based text edits and structural commands (promote/move) work as
documented, with subsections preserved and ESC/focus/persistence behaviors
covered by Pilot tests.

## Dependencies / Enables

- depends_on: Task 3.
- enables: Task 5 (persistence), Task 6 (tutorial trace).
