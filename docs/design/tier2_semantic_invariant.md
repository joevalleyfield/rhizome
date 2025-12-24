# Tier-2 Semantic Invariant: Rendered Absence (Surface-Scoped)

This invariant applies only to projections that are **not intent-bearing and/or
not globally complete**.

## Scope

This invariant **does not apply** to intent-bearing, globally complete surfaces
(e.g. the source-tree projection Sₛ).

It applies to projections where one or more of the following hold:

- absence may be due to partial materialization,
- identity is not explicitly preserved on the surface,
- diffs are not intent-default,
- or P′ cannot distinguish omission from non-representation.

## Terminology

- O: object / semantic graph state.
- Sₓ: surface state (projection instance).
- Pₓ: O → Sₓ (rendering).
- Pₓ′: Sₓ → ΔO (lift / interpretation).
- δₓ: Sₓ → Sₓ′ (surface-local change).

## Invariant

- **Rendered absence in Sₓ has no semantic meaning by default.**
- Only absence introduced via an explicit, liftable surface operation (δₓ
  interpreted by Pₓ′) may convey deletion intent.

## Notes

- This invariant prevents accidental deletion in partial or ambiguous surfaces.
- It is a semantic safety rule, not a capability statement.
- Intent-bearing, globally complete surfaces may override this invariant by
  construction.
