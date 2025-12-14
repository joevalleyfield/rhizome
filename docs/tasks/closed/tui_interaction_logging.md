# TUI Interaction Logging (Caret/Navigation Debug)

Category: viewer / diagnostics  
Depends on: docs/design/interaction_invariants.md,
docs/tutorials/tui_logging_walkthrough.md  
Enables: debugging navigation/caret mismatches without intrusive UX

## Identity

- file_id: tui_interaction_logging
- human_title: TUI Interaction Logging (Caret/Navigation Debug)

## Goal

Add opt-in logging hooks to the TUI to observe navigation/caret decisions (tree
selection → detail focus/scroll) while keeping the default experience quiet.
This is a scoped debug aid to resolve the detail-caret mismatch; it should fit
into a future, broader TUI logging approach.

## In-Scope

- Lightweight logger wiring in the TUI with level control (silent by default).
- Emitting debug lines for tree→detail actions (selection, enter, scroll target,
  caret placement, projection state).
- Keeping logs filterable (standard logging levels / env knob).

## Non-Goals

- Full telemetry or analytics.
- Persisting logs beyond standard output/level-controlled logging.
- Changing user-visible behavior or keybindings.

## Acceptance Criteria

- Running the TUI with a debug log level surfaces tree/detail navigation events,
  computed heading targets, and resulting caret positions.
- Default log level keeps the experience quiet (no new output).
- Logging is resilient across projections and lobby/doc modes.
- The caret mismatch can be diagnosed by replaying the reported steps with debug
  logging enabled.

## Dependencies / Enables

- depends_on: tui_revamp_arc, tui_task1_invariant_guardrails
- enables: diagnosing navigation/caret issues without code changes

## Status

- closed
  - Added opt-in navigation logging (RHTUI_LOG_LEVEL) using a dedicated
    rhizome_tui.nav logger; defaults to warning to keep the UI quiet.
  - Tree→detail flows emit debug records for caret targets and applied positions
    (enter focus, scheduled/applied detail targets), covering lobby/document
    modes and projection fallbacks.
  - Logging is resilient to projection changes and idle refresh suppression in
    document mode, keeping diagnostics focused on caret/selection alignment
    without altering UX.
