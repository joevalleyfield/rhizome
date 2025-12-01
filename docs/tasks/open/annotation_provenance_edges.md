# Annotation / Provenance Edges

## Status
Open

## Goal
Define and introduce first-class provenance edges in the annotation layer, enabling causal, semantic, and execution-level lineage across projections.

## Motivation
Rhizome now has stable node identities and projection metadata, making it possible to model provenance cleanly. This unlocks notebook execution lineage, transcript lineage, and future multi-projection causal overlays.

## Dependencies
- Stable node identity across projections (met).
- BackboneGraph annotation-edge ingestion stable (met).
- Projection metadata schema stable (met).
- Reducers deterministic (met).

### Needs to be done first:
- Definition of annotation edge subtypes/roles.

## Scope
- Define annotation-edge subtypes:
  - `annotates`
  - `derived_from`
  - `executed_from`
  - `references`
  - (extendable for future projections)
- Update schema under `schema/edge_annotation.yaml`.
- Ensure reducers preserve these edges deterministically.
- Add tests:
  - Round-trip preservation
  - Stable UUID semantics
  - Correct attachment to nodes via roles

## Out of Scope
- Notebook-specific provenance (will build upon this).
- DOT visualization (covered in viewer_surface_polish.md).
- Diff semantics (covered in snapshot_diff_ux.md).

## Acceptance
- Provenance edges appear in snapshots with stable, documented semantics.
- Reducers preserve provenance edges without duplication or ordering drift.
- Tests confirm node/edge roles enforceable via schema + reducer logic.