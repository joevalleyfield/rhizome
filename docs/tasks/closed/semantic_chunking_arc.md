# Semantic Chunking & Porcelain Roadmap

- Category: Substrate / Projections / Porcelain
- Depends on: identity_snapshot_epoch_plan.md (closed),
  task_graph_publication_gate.md (open)
- Enables:
- `docs/tasks/closed/chunked_content_model.md`
- `docs/tasks/closed/semantic_chunking_pipeline.md`
- `docs/tasks/closed/lsp_projection.md`
- ast_projection_ephemeral.md
- `docs/tasks/closed/split_join_provenance.md`
- llm_lsp_coherence_boundary.md
- interactive_editing_porcelain.md
- `docs/tasks/closed/lsp_lint_crosswalk.md`
- chunk_reason_schema.md
- (closed) `docs/tasks/closed/chunk_semantic_roles.md` and design note
  `docs/chunk_semantic_roles_design.md`

## Goal

Provide an ordered architectural arc for introducing persistent chunks, LSP-led
segmentation, reversible split/join operations, ephemeral AST editing, and
porcelain event emission—without expanding ontology beyond definition/instance/
annotation or persisting AST structure.

## Deliverables

- Sequenced plan tying the component tasks together:
  1. [`chunked_content_model.md`](../closed/chunked_content_model.md)
     (persistent chunks, spans, provenance),
  2. [`semantic_chunking_pipeline.md`](semantic_chunking_pipeline.md) (LSP-first
     segmentation with deterministic fallbacks),
  3. [`lsp_projection.md`](lsp_projection.md) (documents as projections with
     Rhizome URI/version control),
  4. [`ast_projection_ephemeral.md`](ast_projection_ephemeral.md) (structural
     edits → chunk events),
  5. [`split_join_provenance.md`](split_join_provenance.md) (identity-stable
     operations),
  6. [`llm_lsp_coherence_boundary.md`](llm_lsp_coherence_boundary.md)
     (deterministic events for both),
  7. [`interactive_editing_porcelain.md`](interactive_editing_porcelain.md) (TUI
     and future clients emitting events and reloads).
- Semantic role + overlap design note: see `docs/chunk_semantic_roles_design.md`
  and overlapping chunk fixtures under `tests/data/chunks/`
  (`sample_overlap_semantic_roles.json`, `sample_python_folding_roles.json`).
- Dependency map aligning tasks to reducers, BackboneGraph, and bundle pipeline,
  emphasizing determinism and append-only provenance.
- Guardrails restating constraints: no new persistent node types; curated
  definition vocabulary; chunk structure + provenance are the persistent
  artifacts; AST remains transient.
- Exit signal: downstream clients (TUI first) can perform interactive edits via
  events, with deterministic projection recompute and stable
  identity/provenance.
