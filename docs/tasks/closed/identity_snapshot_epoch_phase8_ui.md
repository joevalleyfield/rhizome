# Identity Snapshot/Epoch Phase 8 — Optional UI/Tooling

## Summary

- CLI snapshot save now prints canonical SnapshotId and, if provided, a resolved
  SnapshotId via rewrite manifests (additive, non-breaking).
- Added `src/rhizome/tools/snapshot_identity.py` to inspect snapshot canonical
  identity and apply rewrite manifests from the command line.

## Outcome

- Snapshot identity is visible in CLI flows, and rewrite resolution can be
  traced via helper tooling; semantics remain unchanged.
