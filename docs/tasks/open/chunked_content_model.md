# Chunked Content Model (Persistent Spans)

- Category: Substrate / Provenance
- Depends on: identity_snapshot_epoch_plan.md (closed),
  task_graph_publication_gate.md (open)
- Enables: semantic_chunking_pipeline.md, split_join_provenance.md,
  lsp_projection.md

## Goal

Introduce a persistent chunk abstraction (chunk ids + span ranges) that becomes
the canonical unit for document-level provenance and rewrites, without adding
new persistent node types or expanding the definition vocabulary.

## Deliverables

- Definition of chunk records: `chunk_id`, source artifact reference, and stable
  span representation `(chunk_id, start, end)` suitable for projections and
  reducer integration.
- Provenance rule: chunk creation/replacement events append-only; chunk ids
  stable across rewrites unless intentionally replaced.
- Identity policy that keeps definition/instance/annotation ontology unchanged
  while making chunks addressable in projections.
- Reducer guardrails for chunk persistence and reassembly invariants.
