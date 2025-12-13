# Task 4: Direct Text Edits and Structural Commands via Palette

Category: viewer / interaction  
Depends on: Task 3  
Enables: Task 5, Task 6

## Goal

Support the tutorial’s edit flow: rename heading text and apply structural transforms explicitly through the palette, preserving subtrees.

## In-Scope

- Inline text edits that do not alter structure.
- Palette commands for promote/demote/move scoped to the active node, with subtree preservation.

## Non-Goals

- New structural operations beyond those needed for the tutorial; keybinding redesign; per-keystroke persistence.

## Acceptance

- “Fix the Structure Calmly” in `docs/tutorials/tui_logging_walkthrough.md` runs end-to-end: cursor in heading, rename works, palette promote to H2 works, palette move after “Current Architecture” works, subtree preserved, no extra confirmations.
- Invariants hold: single cursor in text; structure changes are explicit commands; no mode shifts.

## Decomposition

- Ensure inline text edits affect text only (no structure changes).
- Verify palette opens contextually and offers promote/move actions scoped to active node.
- Confirm promote preserves subtree and adjusts heading level correctly.
- Confirm move places section after “Current Architecture” without extra apply/confirm.
- Replay tutorial edit sequence to validate flow and invariants.

## Dependencies / Enables

- depends_on: Task 3.  
- enables: Task 5 (persistence), Task 6 (tutorial trace).
