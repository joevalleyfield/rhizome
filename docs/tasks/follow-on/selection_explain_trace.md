# Selection Explain Trace

- Category: planning / follow-on
- Purpose: expose step-by-step selection evaluation
- Horizon: follow-on UX/debugging aid
- Outputs: explain-mode output for selectors
- Success signal: users can see how a selector was evaluated

## Goal

Add an optional explain mode that shows traversal steps, candidate sets, and
filters applied during selection evaluation.

## Deliverables

- Explain output mode (flag or subcommand).
- Documentation and example output.
- Tests covering deterministic explain output.

## Exit Criteria

- Users can diagnose why a selector matched or returned empty.
- Default selection output remains unchanged.

## Scope

- Output and diagnostics only; selection semantics unchanged.

## Messiness / Constraints

- Allowed: structured explain output, optional verbosity.
- Not allowed: changes to selector grammar.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/follow-on/selection_explain_trace.md
  - human_title: Selection explain trace
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection_surface_contracts.md

## Lifecycle

- state: active
- progress: 2025-12-22 - task opened
