# Define Tier-2 Deletion Semantics Options

- Category: docs / decisions
- Purpose: enumerate viable deletion semantics without choosing one
- Horizon: Tier-2 normalization
- Outputs: explicit option list with implications
- Success signal: deletion semantics options are bounded and comparable

## Goal

Explicitly enumerate the viable semantic interpretations of deletion using the
normalized projection terminology (P, P′, δ, lift(δ)).

Must include:

1. Explicit deletion only (δ + lift(δ))
2. Omission → conflict
3. Omission → deletion (legacy behavior)

## Scope

Describe implications for:

- projections
- source-tree
- conflicts
- round-trip guarantees

## Non-Goals

- Do NOT select an option.
- Do NOT modify code or tests.
- Do NOT argue for a preference.

## Outcome

Makes the blocking decision explicit and scoped.

## Lifecycle

- state: closed
- progress: 2025-12-23 - task opened
- progress: 2025-12-23 - documented Tier-2 deletion semantics options
