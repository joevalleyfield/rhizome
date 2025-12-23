# Selection Summary Table Output

- Category: planning / follow-on
- Purpose: provide concise, scannable selection output
- Horizon: follow-on UX improvement
- Outputs: table-style summary mode for selections
- Success signal: users can scan kind/path/payload summary quickly

## Goal

Offer a table-like output mode that summarizes selection entries with key fields
(kind, path, payload snippet), optimized for terminal reading.

## Deliverables

- Output mode flag for summary table.
- Documentation and example output.
- Tests covering deterministic table formatting.

## Exit Criteria

- Users can skim selection results without JSON parsing.
- Default output remains unchanged.

## Scope

- Output formatting only; selection semantics unchanged.

## Messiness / Constraints

- Allowed: column truncation, minimal alignment.
- Not allowed: new dependencies for formatting.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/follow-on/selection_summary_table_output.md
  - human_title: Selection summary table output
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection_surface_contracts.md

## Lifecycle

- state: active
- progress: 2025-12-22 - task opened
