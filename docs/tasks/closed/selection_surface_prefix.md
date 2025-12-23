# Selection Surface Prefix

- Category: planning / execution
- Purpose: introduce explicit surface-prefixed selectors for outline selection
- Horizon: near-term selector grammar expansion
- Outputs: selector prefix support + contract updates
- Success signal: outline prefix parses, rejects unknown surfaces, docs updated

## Goal

Allow callers to specify the selection surface explicitly (e.g.,
`outline:/path[...]`) while keeping a clear default for `rhizome select`.

## Deliverables

- Surface prefix parsing for selection (outline / response-outline).
- Rejections for unknown surfaces.
- Updated selection docs and surface contracts.

## Exit Criteria

- Surface prefixes resolve to the response-outline surface.
- Unknown surfaces fail fast with a clear error.
- Selection documentation mentions surface prefixes and defaults.

## Scope

- Add surface prefix grammar for response-outline selection only.
- Keep selection semantics unchanged aside from explicit surface routing.
- Avoid inventing new surface routers or cross-surface composition.

## Messiness / Constraints

- Allowed: optional surface prefix and alias support.
- Not allowed: cross-surface traversal or implicit schema inference.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/open/selection_surface_prefix.md
  - human_title: Selection surface prefix
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection_surface_contracts.md
- Dependencies:
  - depends_on: docs/tasks/closed/response_outline_surface_revision.md
  - depends_on: docs/tasks/closed/response_outline_contract_alignment.md

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-22 - prefix parsing, docs, and tests added
