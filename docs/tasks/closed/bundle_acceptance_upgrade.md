# Structural + Semantic Bundle Acceptance Upgrade

- Category: Seam C
- Depends on: universal_projection_identity.md,
  projection_metadata_harmonization.md
- Requires: universal_projection_identity.md,
  projection_metadata_harmonization.md
- Enables: reducer_invariant_enforcement.md,
  notebook_bridge_identity_semantics.md, porcelain_contract_normalization.md,
  viewer_snapshot_determinism.md, flow_instantiation_refresh.md,
  source_tree_projection.md, notebook_projection.md

## Outcome

- Hardened bundle acceptance to validate edge types, semantic DAG cycles,
  projection UUID conflicts, and annotation section parent/child ordering before
  emitting events.
- Added stable projection metadata validation to bundle edges (via shared
  validator) and made acceptance resilient to malformed proposals with
  structured errors.
- Enforcement is non-destructive: semantic edges continue to allow annotation
  nodes (for markdown uses links), but section-role annotation edges must remain
  tree-shaped.
- Added regression tests covering invalid edge types, section parent conflicts,
  projection UUID collisions, and clarified allowed annotation edge sources.

## Verification

- `pytest tests/bundles/test_bundle_acceptance.py`
- `./ci-local.sh`
