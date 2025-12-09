# Identity Snapshot/Epoch Phase 2 — Snapshot/Epoch Primitives

- Category: Identity / Provenance
- Depends on: identity_snapshot_epoch_phase1_seam.md
- Enables: identity_snapshot_epoch_phase3_wiring.md

## Goal

Introduce content-addressed SnapshotId/EpochId primitives with canonical
serialization and deterministic hashing, independent of node IDs.

## Deliverables

- Canonical serialization helpers for semantic state and epoch headers (sorted,
  schema-versioned bytes).
- Functions:
  - `snapshot_id_from_state(state_bytes)` → `rh:snap:<sha256>`
  - `epoch_id_from_header(header_bytes)` → `rh:epoch:<sha256>`
- Tests asserting determinism (same bytes → same ID; different → different).

## Exit Criteria

- Snapshot/Epoch ID functions exist and are deterministic.
- Serialization rules are documented alongside the helpers.
- Tests cover stability and divergence cases.
