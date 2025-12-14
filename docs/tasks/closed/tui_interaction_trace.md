# TUI Interaction Trace (Session Replay Logging)

Category: viewer / diagnostics  
Depends on: docs/design/interaction_invariants.md,
docs/tutorials/tui_logging_walkthrough.md,
docs/tasks/closed/tui_interaction_logging.md  
Enables: actionable reproduction logs for unexpected TUI behavior

## Identity

- file_id: tui_interaction_trace
- human_title: TUI Interaction Trace (Session Replay Logging)

## Goal

Provide an opt-in session trace that captures navigation and focus changes in
structured form so unexpected TUI behavior can be reproduced without guesswork
when automated tests pass but manual usage reveals surprises.

## In-Scope

- Session-scoped, opt-in logging (env knob) that records:
  - key presses and focus changes
  - tree cursor/selection updates and detail caret targets/applied positions
  - projection/filter mode changes, lobby/doc transitions, and errors
- Structured, timestamped output (e.g., JSON lines) suitable for replaying the
  navigation path; silence by default.
- Redaction guardrails: identifiers/positions only by default (no document body
  or user edits), with an explicit, separate opt-in if full text is ever needed.
- Integration with existing `rhizome_tui.nav` logger and Textual hooks where
  appropriate.

## Non-Goals

- Persistent telemetry or remote upload.
- New UI surfaces or keybindings.
- Changing existing navigation semantics; this is observational only.

## Acceptance Criteria

- With tracing enabled, a sequence of navigation steps (focus, key, selection,
  caret target/applied, projection/filter changes, errors) is recorded with
  timestamps and identifiers sufficient to replay what the user did.
- Default behavior remains silent; enabling requires an explicit opt-in knob.
- Trace emission is resilient across lobby/document modes and projection
  switches.
- Redaction defaults ensure no document content is logged unless explicitly
  enabled.

## Dependencies / Enables

- depends_on: tui_revamp_arc, tui_task1_invariant_guardrails
- enables: faster reproduction of TUI crashes/surprises without manual pairing

## Status

- closed
  - Added env-driven trace logger (RHTUI_TRACE_PATH/LEVEL/INCLUDE_BODIES) using
    JSONL output on rhizome_tui.nav.trace with redaction defaults; defaults keep
    the UI silent.
  - Key/focus/tree-selection/detail-target/projection/filter/lobby-doc events
    emit structured trace records suitable for replaying navigation paths.
  - How to use: launch with `RHTUI_TRACE_PATH=/tmp/rhizome-trace.jsonl`
    (optional `RHTUI_TRACE_LEVEL=DEBUG`), reproduce steps, then inspect JSONL
    lines such as
    `{"kind":"detail_target_apply","entry":"heading:Reducers","row":34,"col":0,"focus":"tree"}`.
    Add `RHTUI_TRACE_INCLUDE_BODIES=1` only if document content must be logged.
