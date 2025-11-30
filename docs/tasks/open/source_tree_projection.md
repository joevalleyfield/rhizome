# Source-Tree Projection (Authoritative Surface)

- Category: Authoritative Surface
- Depends on: universal_projection_identity.md, projection_metadata_harmonization.md,
  bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md,
  notebook_bridge_identity_semantics.md, porcelain_contract_normalization.md,
  viewer_snapshot_determinism.md (flow_instantiation_refresh.md optional)
- Requires: universal_projection_identity.md, projection_metadata_harmonization.md,
  bundle_acceptance_upgrade.md, reducer_invariant_enforcement.md,
  notebook_bridge_identity_semantics.md, porcelain_contract_normalization.md,
  viewer_snapshot_determinism.md (flow_instantiation_refresh.md optional)
- Enables: notebook_projection.md

## Overview

Implement the node-per-file, deterministic source-tree projection as the
authoritative editing surface.

## Deliverables

- Node-per-file schema with deterministic reconstruction of semantic +
  annotation edges.
- Multi-file projection consistency with event-based edits.
- Round-trip guarantees (filesystem ↔ events ↔ graph) including projection
  metadata.
- Authoritative editing interface wired through porcelain and reducers.

## Implementation Plan

- Spec baseline: follow `schema/source-tree-projection.md` for anchor UUIDs,
  required projection hints, `projection:source_tree` tagging, and section/next
  edge derivation from directories.
- Projection engine:
  - Walk `--nodes-dir` (default `nodes/`), load nodes via `rhizome.nodes`, and
    normalize/repair missing projection hints to match `anchor_uuid` for each
    file path.
  - Materialize structural section/next edges using directory containers (root
    anchor `.`/`root`) and `meta.order` when present, otherwise lexical.
- Diff + emission:
  - Compare filesystem view to reducer state/snapshot to compute
    create/update/delete events with deterministic ordering
    (nodes → structural edges → deletions).
  - Preserve existing semantic/annotation edges from canonical state; only
    generate derived section/next edges.
  - Stamp events with projection metadata matching the anchor tuple.
- Porcelain wiring:
- Add `rhizome projection source-tree` (or extend bundle accept) to dry-run and
    apply the diff; support `--snapshot` output for post-apply inspection.
  - Ensure porcelain writes/renames/edit/delete keep `source_tree` projection
    hints in sync so reprojection stays stable across moves/merges.
- Tests:
  - Pytest fixtures for single-file CRUD, sibling reorder (order key/position),
    nested directories, and move/rename while preserving UUID identity.
  - Round-trip: filesystem → events → reducer → snapshot → exporter → identical
    filesystem shape (modulo formatting).
  - Behave scenario that exercises porcelain apply/dry-run against a sample
    tree to verify no-op replays.

## Acceptance

- Projection tests demonstrate deterministic round-trip and stable UUID
  identity.
- Multi-file edits emit correct events; merge scenarios stay consistent with
  reducer invariants.
