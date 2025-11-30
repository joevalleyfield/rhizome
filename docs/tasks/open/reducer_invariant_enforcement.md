# Reducer Invariant Enforcement Layer

- Category: Seam B
- Depends on: universal_projection_identity.md, projection_metadata_harmonization.md, bundle_acceptance_upgrade.md
- Requires: universal_projection_identity.md, projection_metadata_harmonization.md, bundle_acceptance_upgrade.md
- Enables: notebook_bridge_identity_semantics.md, porcelain_contract_normalization.md, viewer_snapshot_determinism.md, flow_instantiation_refresh.md, source_tree_projection.md, notebook_projection.md

## Overview

Enforce lifecycle, ordering, structural, and projection metadata invariants during event replay to make reducers deterministic and safe.

## Deliverables

- Lifecycle enforcement: create → update → delete; forbid update/delete without create; forbid duplicate IDs.
- Ordering invariants: `meta.order` correctness; annotation sequence consistency.
- Structural invariants: semantic DAG validation; node/edge type constraints; no orphaned nodes.
- Projection metadata validation during replay: mismatched projection hints; invalid anchor/path relationships.

## Acceptance

- Replay tests cover lifecycle violations, ordering errors, structural mistakes, and projection metadata mismatches with deterministic failures.
- Happy-path replay remains unchanged in semantics and performance.
