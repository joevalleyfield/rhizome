# Annotation / Provenance Edges

## Status

In progress (schema + helper stack now supports provenance metadata, and bundle
acceptance now emits canonical provenance edges).

## Updates

- Documented the provenance edge subtypes and semantics in
  `schema/edge_annotation.yaml`.

- Added `rhizome/provenance.py` to enumerate the supported roles and expose
  helpers for detecting/validating them, along with
  `tests/provenance/test_provenance_edges.py`.

- Persisted `meta` on `GraphEdge` so provenance tags/timestamps survive graph
  snapshots/diffs, and added coverage via
  `tests/snapshot/test_snapshot_diff.py`.

- Extended the `source_tree` projection planner to emit `references` provenance
  edges linking nodes to their parent containers, complete with provenance
  metadata.

- Added APIs (`build_provenance_edge_*`, `append_provenance_edge_event`) to
  `rhizome.provenance` so projections and notebook bridges can emit vetted
  provenance edges deterministically, alongside tests covering log writes.

- Conversation projection now emits canonical `derived_from` annotation edges in
  both event and structural modes so each message records its provenance to the
  prior turn.

- Enhanced the notebook bridge so each session emits a container node plus
  `references` provenance edges from newly created cells to the container,
  keeping the notebook lineage consistent across replayed logs.

- Bundle acceptance now preserves canonical provenance metadata via
  `rhizome.provenance` so derived/reference annotation edges retain normalized
  roles and auxiliary meta tags when emitted as `edge_created` events.
- Flow instantiation now routes annotation edges that use provenance verbs
  through `rhizome.provenance`, giving them the validated projection metadata
  and meta tagging expected by downstream tooling.
- Source-tree projection now feeds its `references` annotation edges through
  `rhizome.provenance`, ensuring the structural planner reuses the canonical
  metadata semantics before emitting events.
- Audited the repo for any emitters of the canonical verbs (via
  `PROVENANCE_EDGE_ROLES` or literal
  `annotates`/`derived_from`/`executed_from`/`references`) and confirmed only
  the flow instantiator, porcelain `link`, bundle acceptance, notebook bridge,
  and source-tree projection actually emit those edges—each already routes
  through `rhizome.provenance`.
- The porcelain `link` path now switches to annotation edges whenever a
  canonical verb (`annotates`, `derived_from`, `executed_from`, or `references`)
  is supplied so the emitted events reuse our shared provenance helpers.
- `python -m pytest` verifies the emitter surfaces in this change set (including
  the source-tree projection) before progressing further.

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

- Capture provenance metadata (`meta` blocks) on annotation edges so snapshots,
  diffs, and reducers can assert determinism for these relationships.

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
- Snapshot metadata/diff tooling now round-trips edge `meta` so provenance
  tags/timestamps survive replay.
- Documentation (this task file plus `schema/edge.md`) references the new schema
  so reviewers can trace the contract.

## Next Steps

- Continue validating that log/reducer pipelines treat edge `meta`
  deterministically when slicing/replaying provenance-focused sublogs.
- Identify any other new emitters that may need to join the `rhizome.provenance`
  flow before promontory release so the schema semantics remain centralized, and
  keep auditing projection/CLI/tool surfaces as they appear so no canonical
  verbs slip past the helper.
