# Selection Surface Prefix

- Category: planning / placeholder
- Purpose: preserve intent to introduce explicit surface-prefixed selectors
- Horizon: future selector grammar expansion
- Outputs: task placeholder for surface prefixes and attribute predicates
- Success signal: thread retained for when surfaces are ready

## Goal

Keep a lightweight placeholder for future surface-prefixed selectors (e.g.,
`outline:/path[...]` with attribute predicates) once projection routing and
labels are defined.

## Deliverables

- Task placeholder with context and anchors.

## Exit Criteria

- Task exists and is linked to selection surface contracts.

## Scope

- Capture the need for surface prefixes and attribute predicates.
- Defer grammar decisions until surfaces and labels exist.

## Messiness / Constraints

- Allowed: placeholder only.
- Not allowed: designing the full selector grammar now.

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

- state: active
- progress: 2025-12-22 - task opened
