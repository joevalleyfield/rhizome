# Reducer Invariant Enforcement Layer

- Category: Seam B
- Depends on: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md
- Requires: universal_projection_identity.md,
  projection_metadata_harmonization.md, bundle_acceptance_upgrade.md
- Enables: notebook_bridge_identity_semantics.md,
  porcelain_contract_normalization.md, viewer_snapshot_determinism.md,
  flow_instantiation_refresh.md, source_tree_projection.md,
  notebook_projection.md

## Overview

Enforce lifecycle, ordering, structural, and projection metadata invariants
during event replay to make reducers deterministic and safe.

## Outcome

- Reducer validates edge projection metadata during replay using the shared
  validator, rejecting unknown/invalid fields.
- Added replay safeguards for malformed edges; regression tests cover missing
  fields and bad projection metadata in reducer.

## Notes

- Notebook bridge projection metadata now includes UUIDs in event envelopes to
  keep downstream identity resolution consistent with projection hints.

## Verification

- `./ci-local.sh`
