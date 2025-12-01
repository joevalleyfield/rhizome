# Snapshot Canonicalization Prep (Acceptance Tests)

## Status
Open

## Goal
Introduce a minimal acceptance-test harness to validate snapshot canonicalization from the event layer up, ensuring downstream diff UX is grounded on stable semantics.

## Motivation
We need a test surface that catches non-determinism in snapshots before diff logic is introduced. These tests confirm canonicalization rules from `snapshot_diff_prep_canonicalization.md` are enforced.

## Dependencies
- `snapshot_diff_prep_canonicalization.md` (field-order rules).
- Stable reducer semantics (met).
- Stable bundle→sublog operator (met).

## Scope
- Add a canonicalization test suite under `tests/snapshot/`.
- Validate:
  - Stable field ordering
  - Stable list ordering (nodes, edges)
  - Stable projection metadata shape
- Introduce a “golden snapshot” pattern with deterministic replays.

## Out of Scope
- Human-friendly diffing.
- CLI plumbing.
- Extra viewer surfaces.

## Acceptance
- Canonicalization tests fail on any deviation in ordering, field presence, or structural normalization.
- Golden snapshots survive reducer upgrades unless intentional schema changes are made.