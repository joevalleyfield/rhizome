# Identity Snapshot/Epoch Phase 8 — Optional UI/Tooling

- Category: Identity / Provenance
- Depends on: identity_snapshot_epoch_phase7_guardrails.md
- Enables: future provenance visualization tasks

## Goal

Surface SnapshotId/EpochId and rewrite chains in UX/tooling without altering
core semantics.

## Deliverables

- TUI/debug surfaces that display SnapshotId/EpochId alongside existing identity
  info.
- CLI helpers to list snapshots/epochs and trace manifest resolution for a given
  SnapshotId.
- Lightweight tests/demos showing the new visibility.

## Exit Criteria

- UI/CLI exposure remains additive and non-breaking.
- Snapshot/epoch visibility aids provenance debugging without impacting node
  identity flows.
