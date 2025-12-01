# Viewer & Snapshot Determinism Pass

- Category: Consistency
- Depends on: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md,
  porcelain_contract_normalization.md
- Requires: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md,
  porcelain_contract_normalization.md
- Enables: flow_instantiation_refresh.md, source_tree_projection.md,
  notebook_projection.md

## Outcome

- Viewer text output now shows projection hints when `--show-projection` is set
  (annotations and edges), with regenerated fixtures for annotations.
- Deterministic ordering preserved; snapshot outputs remain unchanged but
  verified in CI.

## Verification

- `./ci-local.sh`
