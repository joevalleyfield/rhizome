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
moving between tree and detail, so navigation feels consistent with the tutorial
and invariants.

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
- enables: reliable document browsing per
  `docs/tutorials/tui_logging_walkthrough.md`

## Status

- closed
  - Tree selection updates the detail pane immediately when focus returns, using
    heading spans to position the caret.
  - Inline edits remain stable across tree navigation and idle refresh;
    document-mode background refresh is suppressed to avoid stale overwrites.
  - Title sits above the tree and focuses/activates cleanly (up/down/enter/esc),
    keeping detail aligned with the active section without dummy nodes.
  - Projection cycling in document view preserves identity text unless a
    non-identity detail render is explicitly available, preventing mismatched
    detail content.
