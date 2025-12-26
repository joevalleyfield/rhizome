# Workspace Existence vs Boundary Semantics (Crosswalk)

Status: draft crosswalk (informative, non-normative)

## Purpose

Describe the relationship between workspace existence (as framed by projection
declaration) and workspace jurisdiction (as framed by boundary markers). This
crosswalk is descriptive and intended to surface alignment, tension, and open
questions.

## Anchor statements

From `docs/design/positions/workspace_identity_projections_fidelity.md`:

- "A workspace exists only if at least one projection is declared."
- "A workspace is defined by the agreement between an event substrate and a
  declared set of projections that interpret it."

From `schema/workspace-root.md`:

- "A Rhizome workspace root is an explicit marker that declares jurisdiction
  over a filesystem tree."
- "The workspace root is not a projection and does not create canonical state by
  itself; it is the precondition that makes other rules valid."

## Alignment points

- Both views treat workspace semantics as context-dependent: a boundary alone
  does not mint canonical meaning, and a projection declaration alone is not an
  event.
- Jurisdiction sets the permissible region for canonical projection, while
  projection declaration defines which surfaces are eligible within that region.

## Resolved position

- The boundary marker establishes jurisdiction only; it is not a workspace and
  does not imply interpretation, legitimacy, or synchrony.
- Workspace existence requires at least one declared projection and remains an
  environmental fact, not a semantic one.
- Tools should not act as a workspace without at least one declared projection;
  boundary-only contexts are not workspaces.
- Workspace existence is defined by a minimal declaration that is necessary and
  sufficient:
  - At least one projection is explicitly declared.
  - The declared projection asserts scope over the boundary's jurisdiction.
  - Each projection's role is declared (complete vs incomplete), with at least
    one complete projection required for full workspace capability.
  - The declaration is environmental metadata, not an event and not replayed.
- No additional requirements are implied (working tree, DVCS checkout, identity
  normalization, or similar mechanics).

## Non-goals

- No changes to boundary enforcement or projection tooling.
- No storage, CLI, or UX mechanics.
