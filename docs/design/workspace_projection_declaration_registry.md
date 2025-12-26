# Workspace Projection Declaration Registry (Concept)

Status: draft design note (informative, non-normative)

## Purpose

Describe a conceptual registry for projection declarations as environmental
metadata, separate from events and projections themselves. This document anchors
future design work without constraining mechanics.

## Anchor statements

From `docs/design/workspace_configuration_projection_declaration.md`:

- "Projection declaration is the act (or fact) of naming which projection
  surfaces are in scope for a workspace instance."
- "Workspace configuration is the set of environmental facts that describe how a
  workspace instance is situated and which projections are declared to interpret
  its event substrate."

From `docs/design/positions/workspace_identity_projections_fidelity.md`:

- "A workspace exists only if at least one projection is declared."

## Conceptual model

A projection declaration registry is a conceptual inventory of the projection
surfaces a workspace instance recognizes. It describes what projections are
eligible to interpret or express intent for the workspace's event substrate,
without implying any change to semantic history.

The registry is environmental context. It is not:

- an event stream,
- a projection surface,
- a persistence format, or
- a command contract.

## What the registry records (descriptive)

The registry may record facts such as:

- Which projections are declared for this workspace instance.
- Which projections are considered complete vs partial in this context.
- Eligibility constraints that scope which projections can express intent.
- Any contextual notes about stewardship or projection interoperability.

These are descriptors of the workspace context, not semantic state transitions.

## Relationship to workspace existence

If a workspace instance is defined by the agreement between an event substrate
and declared projections, the registry is how that declaration is
conceptualized. It allows multiple workspace instances to steward the same
identity while differing in declared projections without treating those
differences as semantic divergence.

Boundary markers establish jurisdiction only; they do not imply a workspace
exists. A workspace exists only when at least one projection is declared, and
that existence remains an environmental fact rather than a semantic one.

Workspace existence is defined by a minimal declaration that is necessary and
sufficient:

- At least one projection is explicitly declared.
- The declared projection asserts scope over the boundary's jurisdiction.
- Each projection's role is declared (complete vs incomplete), with at least one
  complete projection required for full workspace capability.
- The declaration is environmental metadata, not an event and not replayed.

No additional requirements are implied (working tree state, DVCS checkout,
identity normalization, or similar mechanics).

## Relationship to boundary semantics

The workspace boundary defines jurisdiction; the registry defines which
projection surfaces are eligible within that jurisdiction. A boundary marker
alone does not imply declared projections, and declared projections alone do not
expand jurisdiction.

## Open questions

- Should the registry be treated as an explicit artifact or as an inferred
  environmental fact?
- How should projection declaration interact with portability expectations and
  path-relative identity?
- What minimal information is required to make declaration meaningful without
  committing to a storage format?

## Non-goals

- No storage layout, CLI syntax, or implementation details.
- No changes to event schemas, projection contracts, or enforcement behavior.
- No policy decisions about attestation, trust, or UX disclosure.
