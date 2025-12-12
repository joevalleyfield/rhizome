# LLM / LSP Coherence Boundary

- Category: Projections / Editing
- Depends on: `docs/tasks/closed/lsp_projection.md`,
  ast_projection_ephemeral.md,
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
  constrained to chunk ranges; no ontology expansion. Sketch a payload with:
  - `chunk_id` (or list), `span`, `semantic_role`, `reasons` (llm), and
    `provenance` (model/version).
- Guardrails for coherence: LSP signals drive structure; LLM respects chunk
  boundaries and emits events that reducers can replay identically. LLM must
  not introduce new persistent node types.
- Test/fixture plan for mixed LSP+LLM workflows producing stable projections
  (e.g., apply LLM rewrite to a chunk from `tests/data/chunks/sample_task_doc_symbols.json`
  and assert chunk_replaced events carry LLM provenance).

## Exit Criteria

- Rules for LSP-sourced edits vs LLM-sourced rewrites: required span anchoring,
  chunk bindings, and provenance metadata documented.
- Deterministic event representations for LLM operations (rewrite, summarize)
  constrained to chunk ranges; payload includes `chunk_id`/`replaces`,
  `semantic_role`, and `reasons` with LLM provenance.
- Guardrails for coherence captured: LSP signals drive structure; LLM respects
  chunk boundaries and emits replayable events; no new persistent node types.
- Fixtures/tests present:
  - LLM rewrite sample (`tests/data/llm_rewrite/sample_task_doc_llm_rewrite.json`)
    with reducer test (`tests/reducer/test_llm_lsp_coherence.py`).
