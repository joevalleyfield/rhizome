# Selection Evaluator Behavior Tests

- Category: Tests / Selection
- Depends on: selection_surface_schema_contracts.md
- Enables: selection_semantic_predicate_gate.md

## Goal

Lock the structural selection contract in tests so selection behavior is
predictable, refusal conditions are explicit, and empty results are preserved.

## Motivation

Selection is intended to be deterministic and structural. Tests must prevent
future drift toward heuristic matching or implicit semantic fallbacks.

## Deliverables

- Tests covering:
  - Empty selections are successful outcomes.
  - Unknown surface errors.
  - Unknown kind-for-surface errors.
  - Precedence ladder (structural > relational > semantic).

## Constraints

- No new selection grammar beyond what exists.
- No semantic inference tests unless explicitly gated.

## Acceptance

- Failing tests clearly indicate which invariant was violated.
- No tests rely on heuristic matching or substitutions.
