# Selection Invariants Documentation

- Category: Schema / Selection
- Depends on: outline_selection_primitive.md
- Enables: selection_surface_schema_contracts.md

## Goal

Capture the current selection-language invariants as a canonical reference that
states what is guaranteed, what is forbidden, and what is out of scope.

## Motivation

Selection semantics now sit between projections and actions. Without a concise
invariant document, downstream tooling will drift into heuristic or semantic
interpretation, which breaks the structural-first contract.

## Deliverables

- A schema-level doc describing:
  - Structural-first selection behavior.
  - Surface x kind validity rules.
  - Precedence ladder (structural > relational > semantic).
  - Explicit predicate gate for semantic selection.
  - Empty selection as successful outcome.
  - Non-goals and explicit exclusions.

## Constraints

- No concrete CLI grammar or syntax.
- No new behavior beyond documented invariants.

## Acceptance

- The doc is sufficient to implement selection logic without inventing new
  semantics.
- The doc explicitly rejects implicit semantic inference.
