# Semantic Scar Representation (Concept)

- Category: Design / Fidelity
- Depends on: (none)
- Enables: (none)

## Motivation

The DPR states "Information loss is acceptable if it leaves a semantic scar"
while current invariants emphasize determinism and representation of conflicts.
We need a concept note describing what a "semantic scar" means and how it might
be surfaced without prescribing mechanics.

Quoted anchors:

- `docs/design/positions/workspace_identity_projections_fidelity.md`:
  "Information loss is acceptable if it leaves a semantic scar." and "Provenance
  gaps are normal and may be filled in or elided later."
- `docs/design/semantic_assumptions.md`: invalid or inconsistent meaning is
  represented in O rather than suppressed.

## Goal

Define "semantic scar" as a conceptual artifact for acknowledging information
loss or ambiguity, without committing to schema or UX.

## Deliverables

- Design note describing examples of "semantic scar" conditions.
- Crosswalk notes tying scars to provenance gaps or conflict representations.

## Acceptance criteria

- The note is informative and non-normative.
- It does not introduce event types, schemas, or UI requirements.

## Non-goals

- No enforcement rules or disclosure policies.
- No new projection or reducer mechanics.
