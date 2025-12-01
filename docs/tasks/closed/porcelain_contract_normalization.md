# Porcelain Contract Normalization (UUID-first)

- Category: Seam C
- Depends on: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md
- Requires: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md
- Enables: viewer_snapshot_determinism.md, flow_instantiation_refresh.md,
  source_tree_projection.md, notebook_projection.md

## Outcome

- Porcelain resolution now honors UUID-first precedence with partial UUID
  matching via the shared resolver; tests cover the prefix path.
- No behavior changes to CLI operations; CI remains green.

## Verification

- `./ci-local.sh`
