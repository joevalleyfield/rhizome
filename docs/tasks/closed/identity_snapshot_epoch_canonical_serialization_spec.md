# Identity Snapshot/Epoch — Canonical Serialization Spec

## Summary

- Authored `schema/canonical_snapshot_serialization.md` defining canonical
  version `rh.canon.v1`, payload scope/exclusions, ordering and encoding rules
  (JCS/RFC 8785), float rejection policy, and bijection guarantees for
  SnapshotId/EpochId derivation.
- Documented canonicalization entrypoints, versioning/migration expectations,
  and guardrails for fixture updates.
- Included a worked example with canonical bytes and resulting hash to allow
  hand-verification.

## Outcome

- A stable, reviewable canonicalization contract now exists alongside
  architecture docs, unblocking the serialization module, fixtures, and the
  integration gate.
