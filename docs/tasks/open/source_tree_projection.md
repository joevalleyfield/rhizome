# Source-Tree Projection (Authoritative Surface)

- Category: Authoritative Surface
- Depends on: universal_projection_identity.md, projection_metadata_harmonization.md, bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md, porcelain_contract_normalization.md, viewer_snapshot_determinism.md (flow_instantiation_refresh.md optional)
- Requires: universal_projection_identity.md, projection_metadata_harmonization.md, bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md, porcelain_contract_normalization.md, viewer_snapshot_determinism.md (flow_instantiation_refresh.md optional)
- Enables: notebook_projection.md

## Overview

Implement the node-per-file, deterministic source-tree projection as the authoritative editing surface.

## Deliverables

- Node-per-file schema with deterministic reconstruction of semantic + annotation edges.
- Multi-file projection consistency with event-based edits.
- Round-trip guarantees (filesystem ↔ events ↔ graph) including projection metadata.
- Authoritative editing interface wired through porcelain and reducers.

## Acceptance

- Projection tests demonstrate deterministic round-trip and stable UUID identity.
- Multi-file edits emit correct events; merge scenarios stay consistent with reducer invariants.
