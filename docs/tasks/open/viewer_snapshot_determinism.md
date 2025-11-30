# Viewer & Snapshot Determinism Pass

- Category: Consistency
- Depends on: universal_projection_identity.md, projection_metadata_harmonization.md, bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md, porcelain_contract_normalization.md
- Requires: universal_projection_identity.md, projection_metadata_harmonization.md, bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md, porcelain_contract_normalization.md
- Enables: flow_instantiation_refresh.md, source_tree_projection.md, notebook_projection.md

## Overview

Ensure viewers and snapshot serializers reflect projection hints, UUID identity, ordering, and annotation roles deterministically.

## Deliverables

- `viewer.text` and `viewer.dot` include projection hints, UUID identity, correct ordering, and annotation roles.
- Snapshot serializer is deterministic even with large annotation trees.
- Validate `snapshot → bundle → snapshot` round-trip.
- Add a viewer mode that surfaces projection lineage/debug metadata.

## Acceptance

- Tests show deterministic viewer output and snapshot round-trips with stable ordering.
- Debug/lineage viewer mode is documented and exercised in tests or fixtures.
