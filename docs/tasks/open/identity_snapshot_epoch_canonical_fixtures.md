# Identity Snapshot/Epoch — Canonical Fixtures & Determinism Checks

- Category: Identity / Provenance
- Depends on: identity_snapshot_epoch_canonical_serialization_module.md
- Enables: identity_snapshot_epoch_integration_gate.md, identity_snapshot_epoch_phase3_wiring.md

## Goal

Prove canonical snapshot/epoch serialization is stable across environments and
versions using golden fixtures and cross-runtime validation before wiring into
projections.

## Deliverables

- Golden fixture set (e.g., `tests/data/canonical_snapshots/`) containing input
  semantic states/headers, expected canonical bytes, and resulting
  SnapshotId/EpochId values.
- Determinism tests that:
  - Fail on any byte-level drift in canonical outputs.
  - Cover ordering, float policy, excluded fields, and version selection.
- A cross-environment check script (Python-targeted) that can be run on
  multiple OS/architectures/Python versions to assert identical hashes; include
  doc notes on how/when to run it.
- Guidance on how fixtures are updated when the canonical version changes (new
  versioned fixtures, never in-place mutation).

## Exit Criteria

- Reproducible golden fixtures exist and are enforced in CI/local runs.
- Documented steps exist to validate determinism across runtimes.
- Any canonicalization drift is detectable before projection wiring proceeds.
