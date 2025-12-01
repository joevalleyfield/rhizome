# Annotation / Provenance Edges

## Status

Closed (initial schema + helpers implemented).

## Updates

- Documented the provenance edge subtypes and semantics in
  `schema/edge_annotation.yaml`.

- Added `rhizome/provenance.py` to enumerate the supported roles and expose
  helpers for detecting/validating them, along with
  `tests/provenance/test_provenance_edges.py`.

## Goal

Define and introduce first-class provenance edges in the annotation layer. They
enable causal, semantic, and execution-level lineage across projections.

## Motivation

Rhizome now has stable node identities and projection metadata, making it
possible to model provenance cleanly. This steady identity unlocks notebook
execution lineage, transcript lineage, and future multi-projection causal
overlays.

## Dependencies

- Stable node identity across projections (met).
- BackboneGraph annotation-edge ingestion stable (met).
- Projection metadata schema stable (met).
- Reducers deterministic (met).

### Needs to be done first

- Definition of annotation edge subtypes/roles (complete via
  `schema/edge_annotation.yaml`).

## Scope

- Define annotation-edge subtypes:
  - `annotates`
  - `derived_from`
  - `executed_from`
  - `references`
  - (extendable for future projections)

- Update schema under `schema/edge_annotation.yaml`.

- Provide a deterministic API (`rhizome.provenance`) that can detect/validate
  the supported roles so reducers and viewers can reason about provenance
  attachments consistently.

- Add targeted tests that cover the new API (role validation and edge
  filtering).

## Out of Scope

- Notebook-specific provenance (will build upon this).
- DOT visualization (covered in viewer_surface_polish.md).
- Diff semantics (covered in snapshot_diff_ux.md).

## Acceptance

- `schema/edge_annotation.yaml` codifies the provenance roles that annotations
  can carry.
- `rhizome.provenance` plus accompanying tests prove the supported roles and
  ensure the detection logic stays deterministic.
- Documentation (this task file plus `schema/edge.md`) references the new schema
  so reviewers can trace the contract.

## Next Steps

- Wire provenance edges into the notebook and projection emitters that will rely
  on the new `role` vocabulary (e.g., execution traces, transcript lineage).
- Consider extending `GraphEdge`/snapshots if auxiliary `meta` fields become
  necessary for provenance tooling and log replay diagnostics.
