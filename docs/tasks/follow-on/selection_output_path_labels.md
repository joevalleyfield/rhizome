# Selection Output Path Labels

- Category: planning / follow-on
- Purpose: show selector-style paths alongside positional paths
- Horizon: follow-on UX refinement
- Outputs: optional path labels derived from outline kind indexing
- Success signal: users can map selection JSON paths to human-friendly selectors

## Goal

Add an option to `rhizome select` output that includes selector-style paths
(e.g. `section[2]/paragraph[1]`) alongside the positional `path` list.

## Deliverables

- Optional flag or output mode that emits selector-style paths.
- Documentation describing the difference between positional paths and selector
  paths.
- Tests covering the new output fields or mode.

## Exit Criteria

- Users can translate selection results back into selectors without manual
  outline traversal.
- Default JSON output remains unchanged unless the flag is used.

## Scope

- Output formatting only; selection semantics unchanged.
- Paths must respect the response-outline kind indexing rules.

## Messiness / Constraints

- Allowed: extra output fields, optional flags.
- Not allowed: changes to selection path semantics.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/follow-on/selection_output_path_labels.md
  - human_title: Selection output path labels
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection_surface_contracts.md

## Lifecycle

- state: active
- progress: 2025-12-22 - task opened
