# Notebook Bridge Identity + Semantics Upgrade

- Category: Seam D
- Depends on: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md
- Requires: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md
- Enables: porcelain_contract_normalization.md, viewer_snapshot_determinism.md,
  flow_instantiation_refresh.md, source_tree_projection.md,
  notebook_projection.md

## Outcome

- Notebook bridge now includes projection UUIDs in event metadata for all cell
  events, aligning envelopes with projection hints.
- Projection metadata is validated on emit (shared validator) to guard against
  malformed origin/path/uuid fields.
- Tests updated to assert projection UUID presence in notebook event metadata.

## Verification

- `pytest tests/notebook/test_bridge.py`
- `./ci-local.sh`
