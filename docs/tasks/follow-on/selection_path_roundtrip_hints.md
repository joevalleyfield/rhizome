# Selection Path Round-Trip Hints

- Category: planning / follow-on
- Purpose: help users round-trip from output paths to selectors
- Horizon: follow-on UX improvement
- Outputs: hints or helper commands to convert paths into selectors
- Success signal: users can reconstruct selectors from selection output

## Goal

Provide helper output or a command that translates positional paths into
selector-style paths, enabling easy round-trip from selection output to new
selectors.

## Deliverables

- Output mode or helper command for path translation.
- Documentation and examples.
- Tests covering path translation correctness.

## Exit Criteria

- Users can derive selectors from selection output without manual outline
  traversal.
- Default output remains unchanged unless requested.

## Scope

- Output helpers only; selection semantics unchanged.

## Messiness / Constraints

- Allowed: optional flags or helper commands.
- Not allowed: changes to selection path semantics.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/follow-on/selection_path_roundtrip_hints.md
  - human_title: Selection path round-trip hints
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection_surface_contracts.md

## Lifecycle

- state: active
- progress: 2025-12-22 - task opened
