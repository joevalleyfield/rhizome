# Identity Snapshot/Epoch — Canonical Serialization Module

- Category: Identity / Provenance
- Depends on: identity_snapshot_epoch_canonical_serialization_spec.md
- Enables: identity_snapshot_epoch_canonical_fixtures.md, identity_snapshot_epoch_integration_gate.md

## Goal

Isolate a focused component that transforms semantic snapshot state into
canonical bytes and then into SnapshotId/EpochId hashes, independent of
projections or storage backends.

## Deliverables

- A dedicated module (e.g., `src/rhizome/identity/canonical.py` or equivalent)
  implementing:
  - `semantic_state -> canonical_bytes -> sha256 -> SnapshotId`
  - `epoch_header -> canonical_bytes -> sha256 -> EpochId`
  - Canonical version selection and validation hooks per the spec.
- Deterministic ordering/encoding enforcement matching the spec (maps,
  sequences, text encoding, float policy).
- Minimal API surface that hides incidental storage IDs and rejects
  non-canonical inputs (e.g., NaN if forbidden).
- Unit tests covering determinism and divergence on intentionally perturbed
  inputs (ordering changes, float variants, excluded fields).

## Exit Criteria

- The canonical serialization path is encapsulated and callable without
  projections or storage concerns.
- SnapshotId/EpochId helpers use the canonical module exclusively.
- Tests prove deterministic behavior across repeated invocations and differing
  input shapes (where spec says they should diverge).
