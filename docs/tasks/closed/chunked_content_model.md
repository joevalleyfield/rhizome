# Chunked Content Model (Persistent Spans)

- Category: Substrate / Provenance
- Depends on: identity_snapshot_epoch_plan.md (closed),
  task_graph_publication_gate.md (open)
- Enables: semantic_chunking_pipeline.md, split_join_provenance.md,
  lsp_projection.md

## Goal

Introduce a persistent chunk abstraction (chunk ids + span ranges) that becomes
the canonical unit for document-level provenance and rewrites, without adding
new persistent node types or expanding the definition vocabulary. Span is an
attribute (not identity); semantic roles justify overlap when spans coincide.

## Deliverables

- Definition of chunk records: `chunk_id`, source artifact reference, and stable
  span representation `(chunk_id, start, end)` suitable for projections and
  reducer integration.
- Provenance rule: chunk creation/replacement events append-only; chunk ids
  stable across rewrites unless intentionally replaced.
- Identity policy that keeps definition/instance/annotation ontology unchanged
  while making chunks addressable in projections.
- Reducer guardrails for chunk persistence and reassembly invariants.

## Approach

- Chunk record shape:
  - `chunk_id`: deterministic UUID derived from
    `(document identity, projection_origin, span digest)`.
  - Span is an attribute, not identity; overlapping spans are allowed when
    semantic roles differ.
  - `source`: document identity (file_id + stable_uuid) and projection path;
    anchors unchanged.
  - `span`: byte/char offsets `[start, end)` plus optional syntax hint (fold
    range id, symbol path).
  - `content_hash`: optional, to validate reassembly while staying append-only.
  - `payload`: chunk text payload for downstream consumers (optional in
    persisted artifacts; present in fixtures/tests).
- Persistence rules:
  - Chunks are not new persistent node types; they live as projection artifacts
    and event payloads.
  - Reducers append chunk events; replacement means emitting new chunks and
    marking predecessors as superseded (append-only).
  - Reassembly proof: ordering + spans must reconstruct the source text exactly
    (or fail fast).
- Semantic roles:
  - `semantic_role` describes what the chunk represents (interpretation), not
    how it was derived; lives alongside `reasons[]`.
  - Overlap is permitted when semantic roles differ; containment edges capture
    nesting; overlap edges/metadata capture intentional overlap.
- Identity guardrails:
  - Chunk ids stable across deterministic segmentations; only change when
    span/content changes.
  - No reused chunk_id for divergent spans; detection in reducer with error on
    collision.
  - Chunks reference existing definition/instance/annotation ids; they do not
    carry independent ontology.
- Reducer expectations:
  - Validate span ordering, non-overlap (unless explicitly allowed for
    annotations), and full-cover policy per projection.
  - Track lineage: `replaces: [chunk_id...]` to preserve provenance for
    split/join.
  - Emit summary view for downstream projections (porcelain/TUI) with chunk
    ordering and provenance links.

## Exit Criteria

- Chunk record schema drafted in `schema/` (or referenced doc) with span/lineage
  fields and derivation rules for `chunk_id`, including semantic role/overlap
  handling. (Drafted in `schema/event.md` chunk events +
  `schema/chunk_reason.md` with `semantic_role` and `reasons[]`; span is an
  attribute; overlap allowed when roles differ.)
- Reducer guardrails and append-only lineage rules documented; collisions and
  overlap behavior specified. (See chunk event section in `schema/event.md` and
  overlap invariants in `docs/chunk_semantic_roles_design.md`.)
- Test/fixture plan for chunk reassembly and lineage (split/join) captured for
  the semantic chunking pipeline task. (Initial chunk fixtures under
  `tests/data/chunks/` now include overlap + folding + symbol-backed cases.)
