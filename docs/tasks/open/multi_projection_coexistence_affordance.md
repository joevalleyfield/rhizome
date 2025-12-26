# Multi-Projection Coexistence Affordance

- Category: Workspace / Projections
- Depends on: docs/tasks/open/workspace_configuration_declaration_affordance.md
- Enables: (none)

## Motivation

Design decision operationalized: "Multiple projections may coexist within a
workspace" and "Projections are interpretations, not sources of truth."
(`docs/design/positions/workspace_identity_projections_fidelity.md`)

The system should allow multiple projections to be declared without treating any
single projection as the canonical source of truth.

## Goal

Make it possible for a workspace to declare and operate with multiple
projections simultaneously, with explicit selection rather than implicit
canonization.

## Deliverables

- A configuration representation that supports multiple declared projections.
- A projection selection surface in workspace context resolution that avoids
  defaulting to an implicit canonical projection.
- Refusal reasons when a requested projection is not declared.

## Acceptance criteria

- Declaring multiple projections does not alter event semantics or replay.
- Tools can target a specific projection by name or role without overwriting
  other declared projections.
- Lack of a declared projection results in a refusal, not implicit creation.

## Non-goals

- No projection interchange or migration workflow.
- No claims about identity equivalence across projections.

## Open questions

- Should projections share a common naming scheme or allow projection-local
  naming?
