# Identity Snapshot/Epoch Phase 4 — JJ-Backed Snapshot Storage (Primary)

## Summary

- Added `src/rhizome/jj_snapshot_store.py` with `store_snapshot_bytes` /
  `load_snapshot_bytes` using a JJ-style content-addressed layout (fanout +
  SnapshotId digest) without Git dependency.
- Included safety checks to reject divergent re-writes for the same SnapshotId.
- Added roundtrip and error-path tests in `tests/jj/test_snapshot_store.py`.

## Outcome

- Snapshot payloads can be persisted and retrieved by SnapshotId via the JJ
  store path; behavior is covered by tests and ready for downstream resolver
  and transport phases.
