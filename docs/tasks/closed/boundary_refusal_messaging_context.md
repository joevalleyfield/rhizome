# Boundary Refusal Messaging Context (Concept)

- Category: Design / Porcelain
- Depends on: (none)
- Enables: (none)

## Motivation

The configuration note frames projection declaration as environmental context,
while boundary refusals today are anchored in jurisdiction alone. We need a
conceptual note on how refusal messaging might acknowledge configuration context
without changing enforcement semantics.

Quoted anchors:

- `docs/design/workspace_configuration_projection_declaration.md`: "Workspace
  configuration is the set of environmental facts" and "Projection declaration
  is the act (or fact) of naming which projection surfaces are in scope."
- `docs/design/positions/workspace_identity_projections_fidelity.md`: "This
  document records current design commitments" and is non-normative.

## Goal

Draft a tone and messaging concept note for boundary refusals that references
configuration context while preserving existing enforcement rules.

## Deliverables

- Informative note describing possible refusal messaging patterns.
- Crosswalk against `schema/workspace-root.md` to ensure no policy drift.

## Acceptance criteria

- The note remains conceptual and does not alter command contracts.
- It distinguishes between jurisdiction refusal and configuration context.

## Non-goals

- No changes to CLI text or tooling behavior.
- No new policy rules or enforcement.
