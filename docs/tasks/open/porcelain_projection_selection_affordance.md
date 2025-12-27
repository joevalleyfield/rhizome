# Porcelain Projection Selection Affordance

- Category: Workspace / Projections
- Depends on: docs/tasks/open/multi_projection_coexistence_affordance.md
- Enables: (none)

## Motivation

Design decision operationalized: "Multiple projections may coexist within a
workspace" and explicit selection is required when projections are ambiguous.
(`docs/design/positions/workspace_identity_projections_fidelity.md`,
`docs/tasks/open/multi_projection_coexistence_affordance.md`)

Current porcelain entrypoints assume a single projection and do not expose
projection choice, which conflicts with declared multi-projection coexistence.

## Goal

Provide a porcelain-level affordance to select a projection explicitly when
multiple projections are declared.

## Deliverables

- A projection selection option in porcelain commands that operate on
  projections (initial focus: source-tree).
- Wiring from porcelain selection into shared projection choice and scope gates.
- Refusal messaging when projection choice is ambiguous or undeclared.

## Acceptance criteria

- When multiple projections are declared, porcelain requires an explicit
  projection selection to proceed.
- When a valid projection is selected, porcelain operations proceed without
  altering event semantics.
- Refusal behavior is consistent with shared workspace gate reasons.

## Non-goals

- No new UX flows beyond a selection flag.
- No projection migration or conversion flows.

## Open questions

- Should porcelain default to a complete projection when only one is complete?
