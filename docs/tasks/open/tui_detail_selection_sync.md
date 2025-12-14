# TUI Detail Selection Sync

Category: viewer / interaction  
Depends on: docs/design/interaction_invariants.md,
docs/tutorials/tui_logging_walkthrough.md  
Enables: predictable document navigation between tree and detail

## Identity

- file_id: tui_detail_selection_sync
- human_title: TUI Detail Selection Sync

## Goal

Ensure the detail pane reflects the currently selected document section when
moving between tree and detail, so navigation feels consistent with the
tutorial and invariants.

## In-Scope

- Keeping detail content in sync with the tree selection when focus shifts.
- Respecting the user’s caret position when changing selection.
- Avoiding delayed jumps or stale content when re-entering the detail pane.

## Non-Goals

- Introducing new navigation modes or keybindings.
- Redesigning palette or overlays.

## Acceptance Criteria

- Selecting a different heading in the tree updates the detail pane to that
  section when the user returns focus to detail.
- No surprise scrolling or caret jumps when switching between tree and detail.
- Tutorial steps that involve reading multiple sections proceed without stale
  detail content.

## Dependencies / Enables

- depends_on: tui_revamp_arc, tui_task1_invariant_guardrails
- enables: reliable document browsing per `docs/tutorials/tui_logging_walkthrough.md`

## Status

- in progress
  - Tree selection now persists inline edits and positions caret using heading
    spans when returning to detail.
  - Remaining: confirm multi-section navigation keeps detail content aligned
    without stale text after idle or projection swaps.
