# Tier-2 Deletion Semantics Options

This document enumerates the viable interpretations of deletion using the
normalized projection terminology. It does not select an option.

## Terminology

- O: object / semantic graph state.
- S: surface state (projection instance).
- P: O → S (rendering).
- P′: S → ΔO (lift / interpretation).
- δ: S → S′ (surface-local change).
- lift(δ): O → O′ (semantic operation, partial).

## Option 1: Explicit deletion only (δ + lift(δ))

Deletion is only asserted when a liftable surface change explicitly encodes
absence via P′. Rendered omission alone has no semantic meaning.

Implications:

- Projections: must expose a liftable deletion operation to assert absence.
- Source-tree: omission is non-semantic unless paired with liftable deletion.
- Conflicts: omissions do not introduce conflicts by themselves.
- Round-trip: omission does not change O; round-trips preserve prior objects
  unless explicit deletion occurs.

## Option 2: Omission → conflict

Rendered omission in P produces a conflict object rather than deletion. Absence
is treated as an unresolved claim of non-existence.

Implications:

- Projections: omission produces a conflict when lifted, not a deletion.
- Source-tree: omission introduces a conflict object tied to the omitted shape.
- Conflicts: omission becomes a first-class conflict with provenance.
- Round-trip: omitted objects persist, with conflicts preserved on conveyance.

## Option 3: Omission → deletion (legacy behavior)

Rendered omission is treated as semantic deletion even without a liftable
surface change. Absence in P implies removal in O.

Implications:

- Projections: omission is interpreted as deletion regardless of P′ intent.
- Source-tree: omitted shapes are removed from O when projecting back.
- Conflicts: omission does not introduce conflicts; it resolves by deletion.
- Round-trip: omission can cause loss of prior objects on round-trip.

## Notes

- This is a decision boundary; it does not prescribe a choice.
- Each option should be evaluated against the Tier-2 invariant.
