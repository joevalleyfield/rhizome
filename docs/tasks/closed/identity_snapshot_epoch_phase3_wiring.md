# Identity Snapshot/Epoch Phase 3 — Wire into Projections

- Category: Identity / Provenance
- Depends on: identity_snapshot_epoch_phase2_primitives.md,
  identity_snapshot_epoch_integration_gate.md
- Enables: identity_snapshot_epoch_phase4_resolver.md

## Goal

Attach SnapshotId/EpochId to projection outputs as additive metadata while
keeping node IDs untouched.

## Deliverables

- Data structures for snapshot and epoch headers (inputs for hashing).
- Reducers/projections emit SnapshotId/EpochId when producing global state
  (without altering node IDs or existing artifacts).
- Provenance tests confirming reproducible snapshot hashes from identical state.

## Exit Criteria

- Projection/reducer flows include SnapshotId/EpochId metadata.
- No churn to node identity semantics or fixtures.
- Deterministic hashing validated through canonical fixtures/cross-env checks.

## Progress

- Task graph projection emits canonical SnapshotId/EpochId with headers and
  tests.
- Backbone graph snapshots now embed snapshot identity (and optional epoch
  headers) while keeping load/fixtures unchanged.
- Remaining: extend identity metadata to any additional projections that emit
  global state and align provenance tests as they land.
