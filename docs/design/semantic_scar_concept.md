# Semantic Scar (Concept)

Status: draft design note (informative, non-normative)

## Purpose

Describe the notion of a "semantic scar" as a conceptual marker for information
loss, ambiguity, or provenance gaps, without prescribing schemas or UX.

## Anchor statements

From `docs/design/positions/workspace_identity_projections_fidelity.md`:

- "Information loss is acceptable if it leaves a semantic scar."
- "Provenance gaps are normal and may be filled in or elided later."

From `docs/design/semantic_assumptions.md`:

- Invalid or inconsistent meaning is represented in the object graph rather than
  suppressed.

## Conceptual framing

A semantic scar is a durable acknowledgment that something was lost,
reinterpreted, or left ambiguous during transformation, projection, or
stewardship changes. It is a marker of fidelity limits, not a claim of absolute
truth.

Examples (conceptual, not prescriptive):

- A projection drop that cannot be reconstructed without external context.
- A rewrite that preserves identity but loses ordering or granularity.
- An import that records provenance gaps or uncertain lineage.

## Relationship to identity and provenance

Semantic scars are compatible with stable identity: identity continuity can
coexist with reduced or ambiguous provenance. Scars do not assert a semantic
change by themselves; they provide context for interpreting the change.

## Open questions

- Should scars be represented as metadata, standalone artifacts, or narrative
  notes in future designs?
- How should scars interact with replay, auditing, or projection round-trips?

## Non-goals

- No event types, schemas, or UI requirements.
- No enforcement of fidelity or disclosure policies.
