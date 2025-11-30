# Flow Instantiation Refresh (Optional Until After 1.0)

- Category: Seam C/B hybrid
- Depends on: universal_projection_identity.md, projection_metadata_harmonization.md, bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md, porcelain_contract_normalization.md, viewer_snapshot_determinism.md
- Requires: universal_projection_identity.md, projection_metadata_harmonization.md, bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md, porcelain_contract_normalization.md, viewer_snapshot_determinism.md
- Enables: source_tree_projection.md, notebook_projection.md

## Overview

Update flow instantiation to emit modern identity and projection metadata while validating edges against reducer invariants.

## Deliverables

- Instance → node emission rules aligned with current identity model.
- Projection metadata added to flow-emitted nodes/events.
- Flow edges validated against reducer invariants.

## Acceptance

- Flow fixtures replay with UUID-based identity and pass reducer invariant checks.
- Invalid flows fail with clear structural or metadata errors.
