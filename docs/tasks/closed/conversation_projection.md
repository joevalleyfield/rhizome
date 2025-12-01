# Conversation Projection (Closed)

- Category: Authoritative Surface
- Depends on: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md,
  porcelain_contract_normalization.md, viewer_snapshot_determinism.md,
  flow_instantiation_refresh.md, source_tree_projection.md,
  notebook_projection.md
- Requires: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md,
  porcelain_contract_normalization.md, viewer_snapshot_determinism.md,
  flow_instantiation_refresh.md, source_tree_projection.md,
  notebook_projection.md
- Enables: downstream transcript-derived surfaces

## Outcome

- Conversation transcripts project deterministically via two modes:
  - **events**: emit `append_message` events preserving role/content order.
  - **structural**: emit annotation nodes with projection UUID hints, ordering,
    and `next` semantic edges.
- Tampermonkey cliptools sample (`tests/data/transcript/cliptools_sample.md`)
  drives segmentation/role detection and regression coverage.
- Projection metadata and hints validated with shared validators; IDs derive
  from `anchor_uuid("conversation", path, turn_index)`.
- CLI
  `python -m rhizome.tools.conversation_bundle --md ... --out ... [--mode events|structural]`
  wires the projection for local use.

## Verification

- `python -m pytest tests/conversation/test_conversation_projection.py`
- `behave features/conversation_projection.feature`
