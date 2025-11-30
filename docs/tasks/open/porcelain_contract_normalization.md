# Porcelain Contract Normalization (UUID-first)

- Category: Seam C
- Depends on: universal_projection_identity.md, projection_metadata_harmonization.md, bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md
- Requires: universal_projection_identity.md, projection_metadata_harmonization.md, bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md
- Enables: viewer_snapshot_determinism.md, flow_instantiation_refresh.md, source_tree_projection.md, notebook_projection.md

## Overview

Normalize porcelain to resolve by UUID first, add projection-aware search, and align operations with event emission contracts.

## Deliverables

- Resolution precedence: `uuid → id → name → lower(name)`.
- Projection-aware search: `(source, path, anchor)` matching and partial UUID resolution.
- Unified porcelain operations around event emission contracts for `edit`, `link`, and `annotate`.
- Improved porcelain error surfacing when acceptance fails.

## Acceptance

- CLI porcelain tests demonstrate UUID-first resolution and projection-aware search.
- Errors clearly surface acceptance failures and missing/ambiguous identities.
