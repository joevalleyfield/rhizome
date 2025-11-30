# Projection Metadata Contract Harmonization

- Category: Seam A
- Depends on: universal_projection_identity.md
- Requires: universal_projection_identity.md
- Enables: bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md, porcelain_contract_normalization.md, viewer_snapshot_determinism.md, flow_instantiation_refresh.md, source_tree_projection.md, notebook_projection.md

## Overview

Define a single projection metadata schema and normalize emission/validation across all projections and porcelain.

## Deliverables

- Canonical schema: allowed, required, and optional fields (slug, order, thread, sheet names, cell paths); error handling for unknown/ignored fields.
- Normalized metadata emission in markdown importer, notebook bridge, bundle importer, flow instantiation, and porcelain annotate.
- Shared validator for projection metadata used by all projections and acceptance paths.

## Acceptance

- Validator catches unknown/invalid metadata and returns structured errors.
- All projections emit metadata that passes the shared validator; regression tests cover markdown, notebook, bundle, and flow paths.
