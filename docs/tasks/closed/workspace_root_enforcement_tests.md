# Workspace Root Enforcement Invariants

- Category: Policy / Tests
- Enables: `docs/tasks/open/workspace_jurisdiction_realization.md`

## Motivation

Enforcement invariants translate jurisdiction policy into refusal and boundary
rules that can be validated without prescribing implementation.

## Goal

Define the minimal set of boundary enforcement invariants required to make
workspace jurisdiction operationally real.

## Deliverables

- Testable invariants that assert:
  - Writes outside jurisdiction are rejected.
  - Nearest root wins when multiple roots exist.
  - Nested roots form hard boundaries.
  - Imports require explicit provenance to cross the boundary.
- Invariants phrased without CLI syntax or schema extension.

## Enforcement Invariants (testable phrasing)

- If no workspace root is discoverable, any tool that would emit events or claim
  canonical meaning must refuse to act.
- If a workspace root is present, event emission, canonical projections, and
  provenance enforcement apply only within that root and its descendants.
- When multiple workspace roots exist, the nearest ancestor root defines the
  active jurisdiction for a given path.
- Crossing from one root jurisdiction to another requires an explicit import
  with recorded provenance.
- Read-only inspection of external material is allowed, but it must not be
  attributed canonical meaning or provenance.

## Exit Criteria

- A reader can identify when tools must refuse to act.
- Invariants add no semantics beyond `schema/workspace-root.md`.

## Outcome

- Documented enforcement invariants in
  `docs/design/workspace_root_enforcement_invariants.md`.
