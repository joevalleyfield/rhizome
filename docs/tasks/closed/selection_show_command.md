# Selection Show Command

- Category: planning / execution
- Purpose: allow re-rendering the saved selection without re-selecting
- Horizon: near-term UX improvement
- Outputs: `rhizome select --show` or `rhizome selection show` command
- Success signal: users can inspect the current selection from disk

## Goal

Introduce a command to render the active selection stored in
`tmp/selection.json` without requiring a new selector input. The output should
mirror `rhizome select` feedback modes (JSON by default, optional tree/preview).

## Deliverables

- Command to load and show the saved selection.
- Optional flags to choose output mode (JSON, tree, preview).
- Documentation and tests for selection show behavior.

## Exit Criteria

- Users can re-display the active selection without re-running select.
- Output modes match those from `rhizome select`.
- Error messages are clear when no selection is present.

## Scope

- Output and CLI surface only; selection semantics unchanged.
- Should not introduce new storage paths beyond `tmp/selection.json`.

## Messiness / Constraints

- Allowed: CLI aliasing, small refactors to share output formatting.
- Not allowed: changes to selection evaluation rules.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/closed/selection_show_command.md
  - human_title: Selection show command
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection_surface_contracts.md

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-22 - added `rhizome select --show` output mode
