# Identity Snapshot/Epoch — Canonical Serialization Spec

- Category: Identity / Provenance
- Depends on: identity_snapshot_epoch_phase1_seam.md, schema/ARCHITECTURE.md
- Enables: identity_snapshot_epoch_canonical_serialization_module.md, identity_snapshot_epoch_canonical_fixtures.md

## Goal

Document a stable, platform-independent canonical serialization contract for
snapshot/epoch semantic state so SnapshotId/EpochId derivation is reproducible
and exclusionary of incidental fields.

## Deliverables

- `schema/canonical_snapshot_serialization.md` describing:
  - Canonical payload shape and required fields vs. excluded/ephemeral data.
  - Ordering rules for maps/sequences/nodes/edges and deterministic encoding
    (UTF-8, no pretty whitespace, explicit byte layout).
  - Float handling policy (NaN/Inf treatment), versioning semantics, and how
    canonical versions are declared and migrated.
  - Bijection expectations (`state ↔ canonical_bytes ↔ SnapshotId/EpochId`) and
    a worked example showing inputs and resulting bytes/hash.
- Definition of canonicalization entrypoints and version identifiers that the
  implementation will target.
- Notes on how changes to the canonical format are gated (e.g., new version,
  fixtures, migration guidance).

## Exit Criteria

- The canonical serialization spec exists alongside architecture docs and can
  be cited by implementers and reviewers.
- Rules are explicit enough to hand-compute canonical bytes for a small example
  and to distinguish semantic vs. storage-incidental fields.
- Downstream tasks can rely on a named canonical version and clear migration
  rules.
