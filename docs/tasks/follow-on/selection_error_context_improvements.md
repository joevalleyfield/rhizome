# Selection Error Context Improvements

- Category: planning / follow-on
- Purpose: improve selection error reporting
- Horizon: follow-on UX improvement
- Outputs: clearer error messages with context
- Success signal: users can resolve selector errors quickly

## Goal

Improve error messages for selection failures by including context such as the
step that failed, expected kinds, and available children counts when relevant.

## Deliverables

- Error message improvements for selector parsing and evaluation.
- Documentation on error shapes.
- Tests covering error messaging.

## Exit Criteria

- Errors are actionable and point to the failing step.
- Default semantics remain unchanged.

## Scope

- Errors and diagnostics only; selection semantics unchanged.

## Messiness / Constraints

- Allowed: richer errors, optional verbosity.
- Not allowed: changes to selector grammar or evaluation.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/follow-on/selection_error_context_improvements.md
  - human_title: Selection error context improvements
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection_surface_contracts.md

## Lifecycle

- state: active
- progress: 2025-12-22 - task opened
