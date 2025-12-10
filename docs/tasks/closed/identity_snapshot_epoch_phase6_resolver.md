# Identity Snapshot/Epoch Phase 6 — History Rewrite Resolver

## Summary

- Added `src/rhizome/snapshot_resolver.py` with `RewriteEntry`, manifest parser,
  and `resolve_snapshot_id` supporting direct, multi-hop, and cycle-guarded
  resolution for snapshot rewrites.
- Tests in `tests/snapshot/test_snapshot_resolver.py` cover single-step,
  chained, cycle, and missing mappings.

## Outcome

- Rewrite manifests can be applied to resolve old snapshot references without
  breaking provenance; resolver logic is covered by tests and ready for
  guardrail/UI phases.
