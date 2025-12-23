# Selection Capture Scriptable Mode

- Category: planning / follow-on
- Purpose: make selection output easier to consume in scripts
- Horizon: follow-on UX/tooling improvement
- Outputs: machine-friendly output options and stability guarantees
- Success signal: scripts can reliably extract selection metadata

## Goal

Define a scriptable mode (or output flag) that emphasizes stable fields and
optional machine-friendly summaries, avoiding mixed human text.

## Deliverables

- Scriptable output mode or format option.
- Documentation outlining stable fields.
- Tests ensuring output stability.

## Exit Criteria

- Scripts can consume selection output without parsing human text.
- Output defaults remain unchanged.

## Scope

- Output formatting only; selection semantics unchanged.

## Messiness / Constraints

- Allowed: new flags, documented guarantees.
- Not allowed: changes to selection evaluation.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/follow-on/selection_capture_scriptable_mode.md
  - human_title: Selection capture scriptable mode
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection_surface_contracts.md

## Lifecycle

- state: active
- progress: 2025-12-22 - task opened
