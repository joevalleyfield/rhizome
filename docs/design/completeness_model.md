# Completeness Model (Normalized)

Status: locked model (design position; non-mechanical)

Purpose: record the normalized completeness model so schema and affordance work
can align without re-litigating notation.

## Definitions

- Ω: the semantic universe (nodes / events).
- 𝒫: the set of all projections.
- 𝒮: the set of all projected surfaces.
- 𝒫ᶜ ⊆ 𝒫: projections whose surfaces are complete over Ω.
- 𝒮ᶜ ⊆ 𝒮: the corresponding complete surfaces.
- 𝒮_incomplete ⊆ 𝒮: partial surfaces (allowed, expected).

Source-tree is one element of 𝒮ᶜ with strong human and filesystem affordances.

## Invariants

1. Existence of completeness ∃ S ∈ 𝒮ᶜ : dom(S) = Ω

2. No semantic dark matter ⋃\_{S ∈ 𝒮} dom(S) = Ω

3. Incomplete surfaces are subsumed ⋃*{S ∈ 𝒮_incomplete} dom(S) ⊆ ⋃*{S ∈ 𝒮ᶜ}
   dom(S) = Ω

## Notes

- This model avoids asserting per-projection totality while preserving global
  semantic completeness.
- Coverage is decoupled from liftability and edit affordance.
- "Universal carrier" denotes membership in 𝒮ᶜ, not a special projection role.
