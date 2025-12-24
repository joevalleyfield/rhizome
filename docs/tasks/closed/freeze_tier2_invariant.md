# Freeze Tier-2 Semantic Invariant

- Category: docs / invariants
- Purpose: record Tier-2 invariant as an explicit project boundary
- Horizon: semantic normalization
- Outputs: documented invariant decision boundary
- Success signal: future tasks can depend on the invariant without restating it

## Goal

Record the Tier-2 invariant as an explicit project decision boundary using the
normalized projection terminology (P, P′, δ, lift(δ)).

Invariant to record:

- Rendered absence (P) has no semantic meaning.
- Only asserted absence introduced by a liftable surface change (δ via P′) may
  convey deletion.

## Scope

- Documentation only.
- No policy choice about deletion semantics yet.

## Non-Goals

- No behavior changes.
- No schema rewrites.
- No code updates.

## Outcome

A stable invariant future tasks can depend on.

## Lifecycle

- state: closed
- progress: 2025-12-23 - task opened
- progress: 2025-12-23 - documented Tier-2 invariant in docs/design
