# Workspace Projection Declaration Registry (Concept)

- Category: Design / Workspace
- Depends on: (none)
- Enables: (none)

## Motivation

The configuration note frames projection declaration as environmental metadata,
separate from events, and the DPR states a workspace exists only if projections
are declared. We need a conceptual registry description that can be cross-walked
against boundary enforcement and projection eligibility without introducing
mechanics.

Quoted anchors:

- `docs/design/workspace_configuration_projection_declaration.md`: "Projection
  declaration is the act (or fact) of naming which projection surfaces are in
  scope for a workspace instance." and "Workspace configuration is the set of
  environmental facts."
- `docs/design/positions/workspace_identity_projections_fidelity.md`: "A
  workspace exists only if at least one projection is declared."

## Goal

Describe a conceptual projection declaration registry (environmental metadata)
with its role in workspace existence and projection eligibility.

## Deliverables

- Design note describing projection declaration facts and their interpretation.
- Cross-walk to `schema/workspace-root.md` and projection eligibility rules.
- Open questions list for later mechanical design.

## Acceptance criteria

- No storage layout, CLI syntax, or implementation details are introduced.
- The registry concept is clearly separated from event semantics.
- The document is suitable for cross-walking against existing invariants.

## Non-goals

- No enforcement or attestation policy is defined.
- No changes to projections, reducers, or porcelain behavior.
