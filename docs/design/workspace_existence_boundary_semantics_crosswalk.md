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

## Tensions and gaps

- Boundary policy assumes a workspace can exist via a marker alone, whereas the
  DPR frames existence as requiring declared projections. The interaction
  between "marker-only" and "projection-declared" workspace states is not
  defined.
- It is unclear whether a workspace without declared projections should be
  treated as a boundary-only jurisdiction (no canonical meaning) or as a
  misconfigured workspace instance.

## Questions for follow-up

- Should projection declaration be required to recognize a workspace instance,
  or is the boundary marker sufficient for jurisdiction but not existence?
- How should tools behave when a boundary is present but no projections are
  declared (refuse, warn, or treat as read-only)?

## Non-goals

- No changes to boundary enforcement or projection tooling.
- No storage, CLI, or UX mechanics.
