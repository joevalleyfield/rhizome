# Notebook Projection (Closed)

- Category: Authoritative Surface
- Depends on: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md,
  porcelain_contract_normalization.md, viewer_snapshot_determinism.md,
  flow_instantiation_refresh.md, source_tree_projection.md
- Requires: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md,
  porcelain_contract_normalization.md, viewer_snapshot_determinism.md,
  flow_instantiation_refresh.md, source_tree_projection.md
- Enables: conversation_projection.md

## Outcome

- Notebook projection contract locked to projection UUID identity: cell events
  and annotation nodes carry `{source, path, anchor, slug, uuid}` hints with
  `projection:notebook` tagging and order metadata aligned to source-tree
  semantics.
- Event-based notebook edits (create/update/delete) replay deterministically
  into annotation nodes with sequential `next` edges; bridge/CLI wiring keeps
  projection metadata validated alongside reducer invariants.
- Regression coverage exercises round-trips from notebook sessions to events to
  graphs/snapshots and CLI pathways, ensuring projection metadata validation
  stays consistent.

## Verification

- `python -m pytest tests/notebook/test_bridge.py`
- `python -m pytest tests/notebook/test_cell_replay_snapshot.py`
- `python -m pytest tests/notebook/test_notebook_bridge_cli.py`
- `python -m pytest tests/projection/test_projection_metadata_validation.py`
- `behave features/notebook.feature`
