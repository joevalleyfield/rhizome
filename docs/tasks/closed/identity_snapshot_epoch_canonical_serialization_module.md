# Identity Snapshot/Epoch — Canonical Serialization Module

## Summary

- Added `src/rhizome/canonical_snapshot.py` implementing `rh.canon.v1`
  canonicalization for snapshots and epoch headers with SHA256-derived
  SnapshotId/EpochId helpers and validation (version check, finite float guard,
  mapping enforcement).
- Determinism and divergence coverage added in
  `tests/rhizome/test_canonical_snapshot.py`.

## Outcome

- Canonical serialization is encapsulated and callable without projection or
  storage dependencies, unblocking wiring and storage phases.
