# Snapshot Canonicalization Prep (Acceptance Tests)

## Status

Completed

## Goal

Introduce a canonicalization acceptance-test harness that validates snapshot
production from the event layer up so downstream diff UX can rely on
deterministic semantics.

## Motivation

Snapshot diffing cannot be grounded on noisy JSON without a reproducible
serialization pipeline. These tests now keep ordering, list stability, and
projection metadata shape in check before any UX code touches a snapshot.

## Dependencies

- `snapshot_diff_prep_canonicalization.md` (field-order rules)
- Stable reducer semantics (met)
- Stable bundle→sublog operator (met)

## Implementation

- Added a golden snapshot (`tests/data/snapshot/canonical_simple_flow.json`)
  generated from `tests/data/events/simple_flow.jsonl`.
- Added `tests/snapshot/test_snapshot_canonicalization_acceptance.py` to compare
  run-time snapshots against the golden output, assert sorted node/edge
  ordering, and lock in projection metadata shape.

## Acceptance

- Canonicalization tests now fail if any ordering, projection metadata, or
  serialization detail drifts.
- Golden snapshot survives reducer replays unless a schema update intentionally
  rewrites it.
