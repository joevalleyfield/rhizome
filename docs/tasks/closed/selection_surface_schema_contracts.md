# Selection Surface Schema Contracts

- Category: Schema / Selection
- Depends on: selection_invariants_doc.md
- Enables: selection_evaluator_behavior_tests.md

## Goal

Define the structural kinds and properties available to selection on each
existing projection surface.

## Motivation

Selection must operate strictly within the declared schema of a surface. If the
surface contracts are implicit, selection will either under-specify or invent
kinds, which undermines determinism.

## Deliverables

- Per-surface schema notes covering:
  - Allowed structural kinds.
  - Exposed properties.
  - Supported traversals.
  - Disallowed cross-surface inference.
- A short inventory of known surfaces with pointers to their canonical docs (ex:
  `schema/`, `docs/design/`, or projection-specific files), so the schema
  contracts remain anchored to existing definitions.

## Constraints

- No new projections or schema additions beyond documentation.
- No CLI syntax or UI design.

## Acceptance

- For each existing projection surface, a reader can determine which selection
  kinds and properties are valid and which are invalid.
- Each surface entry names its canonical reference document or module so
  downstream tasks can validate changes against the same source.

## Notes

- Response-outline kinds encode traversable structure or source type; semantic
  intent (ex: "example") is not a kind and belongs in labels or predicates.
