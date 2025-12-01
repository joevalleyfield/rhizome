# Universal Projection Identity (Anchor → UUID Everywhere)

- Category: Seam A
- Depends on: None
- Requires: None
- Enables: projection_metadata_harmonization.md, bundle_acceptance_upgrade.md,
  reducer_invariant_enforcement.md, notebook_bridge_identity_semantics.md,
  porcelain_contract_normalization.md, viewer_snapshot_determinism.md,
  flow_instantiation_refresh.md, source_tree_projection.md,
  notebook_projection.md

## Overview

Extend anchor → UUID identity derivation to every projection and make
porcelain/bundle paths resolve by UUID first. This unifies identity across
markdown, notebooks, flows, and future projections.

## Deliverables

- `anchor_uuid(origin, path, anchor)` applied in markdown, notebook, flow,
  bundle, and future projections (source-tree, transcripts).
- Every emitted node includes `meta.projection_hints.uuid`,
  `meta.projection_hints.source`, `meta.projection_hints.path`,
  `meta.projection_hints.anchor`.
- Porcelain resolution precedence uses
  `projection_uuid → id → name → lower(name)`.
- Bundle acceptance prefers projection UUID resolution.

## Acceptance

- New/updated tests demonstrate UUID-first resolution across projections and
  porcelain commands.
- Bundle acceptance passes when using UUID-only references; fails with clear
  errors when hints are missing or invalid.

## Status

- Implemented anchor-based UUID hints in markdown (existing), notebook bridge,
  and flow instantiation; emitted nodes carry `source/path/anchor/uuid`.
- Porcelain resolution is UUID-first; bundle acceptance prefers projection
  UUIDs.
- Tests:

```sh
python -m pytest tests/notebook/test_bridge.py \
          tests/flows/test_flow_projection_identity.py \
          tests/porcelain/test_projection_resolution.py \
          tests/porcelain/test_resolution_prompt_hints.py
```
