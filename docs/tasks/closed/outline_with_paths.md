# Outline Paths In Response-Outline Output

- Category: planning / execution
- Purpose: expose explicit selector paths in response-outline output
- Horizon: near-term CLI affordance
- Outputs: outline output with paths + docs/tests updates
- Success signal: users can copy a path from outline output and reuse in
  `rhizome select`

## Goal

Add a `--with-paths` option to `rhizome projection response-outline --last` that
prints stable selector paths (e.g., `section[3]/heading[1]`) alongside outline
items, so new users can see what to select and reuse those paths directly.

## Deliverables

- CLI output option for response-outline with explicit selector paths.
- Documentation for the new flag and example workflow.
- Tests covering the new output shape.

## Exit Criteria

- `rhizome projection response-outline --last --with-paths` emits a path per
  outline node in the output stream.
- Paths use the canonical long form (e.g., `section[3]/section[1]/heading[1]`).
- Output remains deterministic and copy-pasteable into `rhizome select`.

## Scope

- Response-outline projection output only (no selection changes yet).
- Paths align with existing selection semantics (implicit root section).
- Provide only the long form for now; no shorthand path syntax.

## Messiness / Constraints

- Allowed: add path rendering to outline output, update docs/tests.
- Not allowed: change selection semantics or introduce new selector grammar.

## Notes

- Consider a future shorthand (e.g., `section[3.1.4]` as sugar for nested
  sections), but keep it out of scope for this task.
- The current user confusion about `section[3]/section` should be resolved by
  explicit paths in the outline output.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/open/outline_with_paths.md
  - human_title: Outline paths in response-outline output
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection_surface_contracts.md

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-22 - added response-outline path output and tests
