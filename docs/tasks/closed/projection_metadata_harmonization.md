# Projection Metadata Contract Harmonization

- Category: Seam A
- Depends on: universal_projection_identity.md
- Requires: universal_projection_identity.md
- Enables: bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md,
  notebook_bridge_identity_semantics.md, porcelain_contract_normalization.md,
  viewer_snapshot_determinism.md, flow_instantiation_refresh.md,
  source_tree_projection.md, notebook_projection.md

## Outcome

- Added a shared projection metadata validator (`validate_projection_hints` /
  `validate_projection_metadata`) with structured errors, unknown-field
  rejection, and alias handling for `source`/`origin`.
- Wired validator into node loading, bundle acceptance, porcelain annotation
  CLI, notebook bridge, and flow instantiation so bad metadata fails fast.
- Expanded projection schema doc with the canonical field set (slug, order,
  thread, sheet, cell_path, uuid) and validation expectations.
- Added regression tests for markdown, notebook, flow, and validator edge cases;
  porcelain prompt fixture updated to include required `source`.

## Verification

- `pytest tests/projection/test_projection_metadata_validation.py`
- `pytest tests/notebook/test_bridge.py`
- `pytest tests/flows/test_flow_projection_identity.py`
- `pytest tests/markdown/test_markdown_bundle.py`
- `pytest tests/cli/annotation/test_append_annotation_cli.py`
