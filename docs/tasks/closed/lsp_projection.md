# LSP-Backed Document Projection

- Category: Projections / Porcelain
- Depends on: semantic_chunking_pipeline.md,
  `docs/tasks/closed/chunked_content_model.md`
- Enables: ast_projection_ephemeral.md, split_join_provenance.md,
  llm_lsp_coherence_boundary.md

## Goal

Treat documents as projections (not nodes) with Rhizome-controlled URI/version
space and LSP `didOpen/didChange` integration that drives chunk segmentation and
provenance-aware updates.

## Deliverables

- Projection contract for documents: URI/version ownership by Rhizome, mapping
  to chunk ids, and event emission rules on changes.
- LSP interaction model for `didOpen/didChange` feeding chunk recomputation and
  projection reloads, without introducing new persistent node types. Prefer
  `textDocument/documentSymbol` as the primary span source; treat folding as an
  optional refinement. Populate `semantic_role` alongside `reasons[]` in chunk
  events (see `schema/event.md` chunk events draft); represent containment vs.
  overlap explicitly when roles differ.
- Deterministic recompute path that aligns document updates with BackboneGraph
  reducers and bundle pipeline.
  - Planning notes for projection reload hooks shared with TUI and other
    porcelain clients.
