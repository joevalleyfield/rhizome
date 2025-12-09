# Identity Snapshot/Epoch Phase 4 — JJ-Backed Snapshot Storage (Primary)

- Category: Identity / Provenance
- Depends on: identity_snapshot_epoch_phase3_wiring.md
- Enables: identity_snapshot_epoch_phase5_git_transport.md,
  identity_snapshot_epoch_phase6_resolver.md

## Goal

Store and load snapshot payloads via JJ’s object store keyed by SnapshotId,
without any Git dependency.

## Deliverables

- Abstractions:
  - `store_snapshot_bytes(snapshot_id, data_bytes)` → None
  - `load_snapshot_bytes(snapshot_id)` → bytes
- Implementation using JJ’s native object storage (or plumbing) as the default
  backend.
- Roundtrip tests verifying data integrity and determinism with SnapshotId.

## Exit Criteria

- Snapshots can be persisted and retrieved via JJ using SnapshotId.
- No reliance on Git for primary storage.
- Tests cover store/load roundtrips.
