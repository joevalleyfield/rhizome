# TUI Detail Cursor Stability

Category: viewer / interaction  
Depends on: docs/design/interaction_invariants.md,
docs/tutorials/tui_logging_walkthrough.md  
Enables: document reading/editing flows without cursor surprises

## Identity

- file_id: tui_detail_cursor_stability
- human_title: TUI Detail Cursor Stability

## Goal

Eliminate cursor snapping in the detail/document view so caret position and
typed edits remain stable during reading and inline editing, matching least
surprise and the interaction invariants.

## In-Scope

- Detail pane focus/blur behavior while viewing a document.
- Preventing background refresh timers from resetting caret position.
- Ensuring typed edits stay visible while focused and after focus changes.

## Non-Goals

- New modes, keybindings, or overlays.
- Structural palette changes beyond preserving caret stability.

## Acceptance Criteria

- While in document view, arrow-key navigation within the detail pane keeps the
  caret where the user moves it (no snap-back after delay).
- Typed text remains in the buffer while focused and after focus change (tree ↔
  detail), consistent with `interaction_invariants.md`.
- Replaying `docs/tutorials/tui_logging_walkthrough.md` can include inline edits
  without cursor or text loss.

## Dependencies / Enables

- depends_on: tui_revamp_arc, tui_task1_invariant_guardrails
- enables: inline editing steps in the tutorial without interference

## Status

- closed
  - Detail view now avoids overwriting text while focused and keeps caret stable
    when tree updates occur.
  - Idle refresh in document view no longer reverts inline edits; background
    polling is disabled while viewing/editing documents.
  - Tree title lives above the headings: Up from the first heading focuses the
    title, Down returns to the first heading, Left/Esc on the title returns to
    the lobby, and title activation focuses detail and scrolls to the H1 without
    dummy rows.
  - Document headings stay editable while navigation/caret targets remain
    stable; projection detail rendering no longer steals the document text.
