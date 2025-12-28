# Workspace Existence Gate Affordance

- Category: Workspace / Jurisdiction
- Depends on: docs/tasks/open/workspace_configuration_declaration_affordance.md
- Enables: (none)

## Motivation

Design decision operationalized: "A workspace exists only if at least one
projection is declared" and "Boundary markers establish jurisdiction only; they
do not imply a workspace exists."
(`docs/design/workspace_configuration_projection_declaration.md`,
`docs/design/positions/workspace_identity_projections_fidelity.md`)

The system should refuse to act as a workspace when only a boundary marker is
present and no projections are declared.

## Goal

Make workspace existence an explicit environmental gate grounded in declared
projections.

## Deliverables

- A workspace existence check that requires at least one declared projection.
- Refusal reasons that distinguish "boundary only" from "workspace declared."
- A single, reusable API for "workspace exists" used by entrypoints that assume
  workspace context.

## Acceptance criteria

- Tools refuse with a clear reason when only a boundary marker is present.
- Declared projections are sufficient to pass the gate without any extra
  filesystem or DVCS requirements.
- No new absolute-path identity coupling is introduced in the gate.

## Non-goals

- No projection selection UX or command syntax.
- No changes to event semantics.

## Open questions

- Should the existence gate be invoked before or after event substrate
  availability checks?
