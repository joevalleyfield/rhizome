# Structural + Semantic Bundle Acceptance Upgrade

- Category: Seam C
- Depends on: universal_projection_identity.md, projection_metadata_harmonization.md
- Requires: universal_projection_identity.md, projection_metadata_harmonization.md
- Enables: reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md, porcelain_contract_normalization.md, viewer_snapshot_determinism.md, flow_instantiation_refresh.md, source_tree_projection.md, notebook_projection.md

## Overview

Tighten bundle acceptance with structural, semantic, and metadata validation plus clear human-readable errors.

## Deliverables

- Validate node types (definition / instance / annotation only).
- Validate edges: allowed edge kinds/roles, semantic DAG safety, annotation edges only where appropriate.
- Validate projection metadata shape: correct fields, path/anchor semantics, stable UUID consistency.
- Validate bundle ordering constraints (annotation section tree).
- Introduce human-readable acceptance errors with actionable messages.

## Acceptance

- Bundle fixtures covering valid/invalid cases; acceptance rejects invalid bundles with clear reasons.
- Round-trip tests show accepted bundles replay cleanly and emit expected events.
