# Flow Instantiation Refresh (Closed)

- Category: Seam C/B hybrid
- Depends on: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md,
  porcelain_contract_normalization.md, viewer_snapshot_determinism.md
- Requires: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md,
  porcelain_contract_normalization.md, viewer_snapshot_determinism.md
- Enables: source_tree_projection.md, notebook_projection.md

## Outcome

- Flow instantiation now emits UUID-based instance IDs derived from canonical
  projection paths, with projection hints/metadata
  (source/path/anchor/slug/uuid) on nodes and edges.
- Edge payloads carry projection metadata; reducer invariants run during build
  to reject structural issues (e.g., semantic cycles) before writing logs.
- Flow fixtures, bundle subsets, viewer/snapshot goldens updated to reflect UUID
  identity.

## Verification

- `python -m pytest tests/flows/test_flow_projection_identity.py`
- `python -m pytest tests/bundles/test_bundles.py`
- `python -m pytest tests/bundles/test_bundle_acceptance.py`
- `python -m pytest tests/snapshot/test_snapshot.py`
