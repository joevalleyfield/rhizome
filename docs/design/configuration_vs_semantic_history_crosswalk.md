# Configuration vs Semantic History (Crosswalk)

Status: draft crosswalk (informative, non-normative)

## Purpose

Clarify how workspace configuration (environmental metadata) differs from event
semantics, and where that distinction is already implied in existing Rhizome
invariants. This note is descriptive and intended for design alignment, not
enforcement.

## Anchor statements

From `docs/design/workspace_configuration_projection_declaration.md`:

- "Workspace configuration is the set of environmental facts that describe how a
  workspace instance is situated and which projections are declared to interpret
  its event substrate."
- "Configuration can change without implying a semantic change. Conversely,
  events can occur without changing configuration."

From `docs/design/positions/workspace_identity_projections_fidelity.md`:

- "Workspace configuration is environmental fact, not semantic fact."

From `schema/operations.md`:

- "Events are the canonical record of operations."
- "Events capture provenance and projection metadata but do not grant authority
  to the emitting surface."

From `schema/workspace-root.md`:

- "The workspace root is not a projection and does not create canonical state by
  itself; it is the precondition that makes other rules valid."

## Alignment points

- Configuration is environmental context; events are the semantic record. This
  is consistent with operations being recorded as events and with the workspace
  root acting as a boundary condition rather than a stateful projection.
- Projection declaration frames eligibility and stewardship without being a
  replayed semantic action, aligning with the notion that projections do not
  grant authority over operations.

## Tensions and gaps

- Existing schema documents do not define a concrete "configuration" artifact or
  registry; the concept is present but not formalized.
- Event metadata already captures projection context, but the relationship
  between declared projections and event provenance is not explicitly mapped.

## Questions for follow-up

- Where should configuration facts live in the documentation tree (design note
  vs schema adjunct)?
- Should boundary policy references include explicit mention of configuration as
  environmental context?

## Non-goals

- No changes to event schemas, projection contracts, or refusal behavior.
- No CLI, storage, or UX mechanics.
