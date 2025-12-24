# Tier-2 Semantic Invariant: Rendered Absence

This document freezes the Tier-2 semantic invariant using normalized projection
terminology.

## Terminology

- O: object / semantic graph state.
- S: surface state (projection instance).
- P: O → S (rendering).
- P′: S → ΔO (lift / interpretation).
- δ: S → S′ (surface-local change).
- lift(δ): O → O′ (semantic operation, partial).

## Invariant

- Rendered absence in P has no semantic meaning.
- Only asserted absence introduced by a liftable surface change (δ via P′) may
  convey deletion.

## Notes

- This invariant is a decision boundary, not a deletion policy.
- It does not imply behavior changes; it exists to anchor future decisions.
