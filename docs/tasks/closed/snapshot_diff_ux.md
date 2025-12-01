# Snapshot Diff UX

## Status

Completed

## Goal

Provide structured, per-field diff semantics for snapshots. These diffs enable
human-readable comparisons, porcelain integration, and regression-proof testing
across projections.

## Motivation

With canonical snapshots in place, Rhizome can expose a stable diff surface that
highlights actual semantic changes rather than structural noise. This surface is
foundational for provenance, visualization, and higher-level tooling.

## Dependencies

### Must be completed first

- `snapshot_diff_prep_canonicalization.md`
- `snapshot_diff_prep_acceptance_tests.md`

### Already met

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

## Implementation Plan

- [x] Capture structural changes vs metadata diffs for nodes/edges in
      `rhizome.snapshot.diff_snapshots`.
- [x] Emit field-level metadata diffs with deterministic ordering so CLI JSON
      and future viewers can rely on stable keys.
- [x] Document the richer diff output in `docs/snapshot.md` and keep
      `snapshot_diff_ux.md` aligned with implementation progress.

## Progress

- Completed: structured diff output (structure + metadata) now available via
  `rhizome.tools.snapshot diff`.

## Out of Scope

- Visualization-layer diffing (DOT-based diffs).
- Annotation/provenance-specific diff modes.

## Acceptance

- Diff output is deterministic under replay.
- Diff distinguishes structure vs metadata modifications.
- Tests ensure diff semantically aligns with canonicalization rules.
