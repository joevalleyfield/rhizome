# Snapshot Diff UX

## Status
Open

## Goal
Provide structured, per-field diff semantics for snapshots, enabling human-readable comparisons, porcelain integration, and regression-proof testing across projections.

## Motivation
With canonical snapshots in place, Rhizome can expose a stable diff surface that highlights actual semantic changes rather than structural noise. This is foundational for provenance, visualization, and higher-level tooling.

## Dependencies
### Must be completed first:
- `snapshot_diff_prep_canonicalization.md`
- `snapshot_diff_prep_acceptance_tests.md`

### Already met:
- BackboneGraph identity stability.
- Projection metadata stability.
- Porcelain surfaces for `snapshot show` / `snapshot export`.

## Scope
- Define diff grammar:
  - Node added/removed
  - Edge added/removed
  - Metadata field-level changes
- Implement diff engine producing a stable JSON diff structure.
- CLI command: `snapshot diff --a A.json --b B.json`
- Tests validating per-field diffs across projections.

## Out of Scope
- Visualization-layer diffing (DOT-based diffs).
- Annotation/provenance-specific diff modes.

## Acceptance
- Diff output is deterministic under replay.
- Diff distinguishes structure vs metadata modifications.
- Tests ensure diff semantically aligns with canonicalization rules.