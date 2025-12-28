# Projection Scope Jurisdiction Affordance

- Category: Workspace / Jurisdiction
- Depends on: docs/tasks/open/workspace_configuration_declaration_affordance.md
- Enables: (none)

## Motivation

Design decision operationalized: "The declared projection asserts scope over
boundary jurisdiction" and boundary markers only establish jurisdiction.
(`docs/design/workspace_configuration_projection_declaration.md`)

The system needs a way to refuse projections that do not claim the boundary
jurisdiction they are asked to operate within.

## Goal

Make projection scope and boundary jurisdiction compatibility an explicit gate
for projection eligibility.

## Deliverables

- A projection scope declaration captured in workspace configuration.
- A check that validates the projection scope against boundary jurisdiction
  before projection operations.
- Refusal reasons that differentiate "scope mismatch" from other workspace
  boundary failures.

## Acceptance criteria

- Projection operations refuse when scope does not cover the boundary
  jurisdiction.
- Jurisdiction checks do not imply workspace existence by themselves.
- Scope enforcement does not add absolute-path identifiers to event data.

## Non-goals

- No concrete boundary marker or storage layout choices.
- No schema changes to event payloads.

## Open questions

- Should scope be a semantic label or a boundary-relative path token?
