# Source-Tree Projection (Closed)

- Category: Authoritative Surface
- Depends on: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md,
  porcelain_contract_normalization.md, viewer_snapshot_determinism.md
  (flow_instantiation_refresh.md optional)
- Requires: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md,
  porcelain_contract_normalization.md, viewer_snapshot_determinism.md
  (flow_instantiation_refresh.md optional)
- Enables: notebook_projection.md

## Outcome

- Source-tree planner preserves existing projection UUIDs while refreshing
  path/anchor/slug, keeping identity stable across filesystem moves and renames.
- Porcelain edit/rename refresh source-tree projection hints/tags on write, so
  reprojection stays aligned with on-disk paths without inventing new nodes.
- Projection/CLI tests now cover rename/move flows to verify node updates (not
  create/delete) and structural edge rewiring under path changes.

## Verification

- `python -m pytest tests/projection/test_source_tree_projection.py tests/cli/test_source_tree_cli.py`
