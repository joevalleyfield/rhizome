# LLM / LSP Coherence Boundary

- Category: Projections / Editing
- Depends on: lsp_projection.md, ast_projection_ephemeral.md,
  `docs/tasks/closed/split_join_provenance.md`
- Enables: interactive_editing_porcelain.md, notebook/editor integrations

## Goal

Define the boundary between LSP-driven spans/edits and LLM-driven rewrites/
summaries, ensuring both are captured as deterministic, append-only events bound
to chunks and compatible with the bundle pipeline.

## Deliverables

- Rules for LSP-sourced edits vs LLM-sourced rewrites: required span anchoring,
  chunk bindings, and provenance metadata.
- Deterministic event representations for LLM operations (rewrite, summarize)
  constrained to chunk ranges; no ontology expansion.
- Guardrails for coherence: LSP signals drive structure; LLM respects chunk
  boundaries and emits events that reducers can replay identically.
- Test/fixture plan for mixed LSP+LLM workflows producing stable projections.
