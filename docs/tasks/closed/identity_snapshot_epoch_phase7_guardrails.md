# Identity Snapshot/Epoch Phase 7 — Guardrails & Docs

## Summary

- Added guardrail test to assert node ID generation remains UUIDv4/v5-based
  (`tests/ids/test_ids.py` version check).
- Documented additive snapshot/epoch identity rules, canonicalization anchor,
  and rewrite resolution expectations in `schema/ARCHITECTURE.md` (node IDs
  unchanged; snapshots/epochs content-addressed; resolver required).
- Existing provenance/resolver coverage in place to keep SnapshotId behavior
  stable.

## Outcome

- Identity separation and stability are documented and guarded by tests;
  provenance work can proceed with confidence that node IDs remain unchanged and
  snapshot/epoch metadata is additive with rewrite support.
