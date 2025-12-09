# Identity Snapshot/Epoch Phase 5 — Optional Git Transport

- Category: Identity / Provenance
- Depends on: identity_snapshot_epoch_phase4_jj_storage.md
- Enables: identity_snapshot_epoch_phase6_resolver.md

## Goal

Provide optional Git blob storage for snapshots as a transport/dedup layer
without letting Git object IDs define semantic identity.

## Deliverables

- Optional helpers:
  - `write_snapshot_to_git(snapshot_id, data_bytes) -> GitObjectId`
  - `read_snapshot_from_git(snapshot_id) -> bytes` (if stored)
- Clear separation: SnapshotId remains the semantic key; Git object IDs are
  incidental.
- Tests confirming Git roundtrip works when enabled and remains optional.

## Exit Criteria

- Git integration is purely optional; JJ remains the primary backend.
- Snapshot identity is unaffected by Git object hashes.
- Tests validate optional roundtrip behavior.
