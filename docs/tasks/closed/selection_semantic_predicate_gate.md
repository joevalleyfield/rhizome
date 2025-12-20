# Selection Semantic Predicate Gate

- Category: Selection / Semantics
- Depends on: selection_evaluator_behavior_tests.md
- Enables: (none)

## Goal

Add explicit predicate gating to selection so semantic interpretation is only
allowed when the selector visibly opts into it.

## Motivation

Selection must remain structural by default. Semantic inference is permitted
only when explicitly requested, otherwise structural meaning drifts.

## Deliverables

- Selection support for an explicit semantic predicate gate.
- Tests proving:
  - Structural selection does not activate semantic behavior.
  - Semantic selection only works when the predicate gate is used.
  - Cross-surface inference requires explicit composition, not a single
    selector.

## Constraints

- No new projections or new semantic models.
- No implicit heuristic matching.

## Acceptance

- Semantic selection behavior is only reachable through explicit predicate
  syntax.
- Cross-surface inference remains explicit and compositional.

## Notes

- Response-outline now treats "example" as a label on code items, not a kind;
  semantic intent remains separate from structural selection.
- Semantic predicate gate uses `?` in selectors (ex: `section?:tail`) to enable
  contains-based matching; ungated selectors require exact matches.
