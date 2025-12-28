# Workspace Projection Role Capability Affordance

- Category: Workspace / Projections
- Depends on: docs/tasks/open/workspace_configuration_declaration_affordance.md
- Enables: (none)

## Motivation

Design decision operationalized: "Each projection's role is declared (complete
vs incomplete), with at least one complete projection required for full
workspace capability."
(`docs/design/workspace_configuration_projection_declaration.md`)

The system should distinguish between incomplete and complete projections when
deciding which operations are possible.

## Goal

Provide a capability gate that requires at least one complete projection for
full workspace operations, while allowing limited operations under incomplete
projections.

## Deliverables

- A projection role flag in workspace configuration (complete vs incomplete).
- Capability checks that require a complete projection for operations that
  assume a full workspace snapshot.
- Refusal reasons that cite missing complete projections.

## Acceptance criteria

- Operations requiring a complete projection refuse when only incomplete
  projections are declared.
- Operations that do not require a complete projection remain available.
- Role declarations remain environmental metadata and are not replayed.

## Non-goals

- No definition of which CLI commands map to which capability tiers.
- No projection reconfiguration workflow.

## Open questions

- Which core operations should be classified as "complete projection required"
  in the first pass?
