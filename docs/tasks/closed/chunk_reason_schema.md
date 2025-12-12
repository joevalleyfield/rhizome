# Chunk Reason Schema (Closed)

- Category: Projections / Chunking / Schema
- Depends on: semantic_chunking_pipeline.md, lsp_projection.md
- Enables: llm_lsp_coherence_boundary.md, interactive_editing_porcelain.md,
  split_join_provenance.md

## Goal

Define a formal schema for chunk justifications so every chunk carries its
reason (what identified it, why it exists, and with what provenance), unifying
LSP symbols, AST nodes, heuristics, and human annotations. The chunker now emits
reasons on every chunk (symbols first; heuristics when LSP yields no spans).
**Status: Done.**

## Deliverables

- Schema definition in `schema/chunk_reason.md` covering:
  - `reason_kind` (symbol|heading|ast|heuristic|annotation|manual)
  - `source` (lsp|parser|heuristic|user)
  - `rule_id` or `symbol_kind` (e.g., Section, Function)
  - `range` (start/end offsets)
  - `message`/`label`
  - `provenance` (tool + version) and optional `confidence`
  - Chunker now fills provenance.tool from the LSP server command when spans
    come from LSP.
- Example event payload shape (`chunk_created`) recorded in
  `schema/chunk_reason.md`.
- Task/docs update to make chunk reasons required for semantic chunking. (Done)
- Fixture plan showing chunk reasons from:
  - LSP `documentSymbol` (e.g., Marksman headings) — fixture added:
    `tests/data/lsp_symbols/sample_task_doc_symbols.json` →
    `tests/data/chunks/sample_task_doc_symbols.json`
  - Heuristic paragraph/list/code-fence splits — fixture:
    `tests/data/chunks/sample_task_doc.json`
  - Optional human annotations
- Event payload sketch for reducers and bundle exports to carry reasons. (Done:
  `schema/chunk_reason.md`)

## Approach

1. Specify the schema fields and allowed values (range semantics, kinds,
   provenance requirements).
2. Map inputs:
   - LSP `documentSymbol` → symbol reason (kind/name/range/provenance).
   - Heuristics → heuristic reason (`rule_id`, `message`, `confidence`).
   - Human/manual → annotation reason.
3. Update semantic chunking docs to require reasons on all chunks; folding
   ranges become optional spans, not primary reasons. Chunker now emits reasons
   for both LSP (symbol/folding) and heuristic paths.
4. Prepare fixtures demonstrating symbol + heuristic reasons for Markdown; add
   event payload examples.
5. Implementation follow-up: wire chunker output to emit reasons and provenance
   where available. (Done.)

## Exit Criteria

- Chunk reasons defined and documented as required for semantic chunking. Done.
- Crosswalk from LSP symbols/heuristics to reasons captured with fixtures. Done.
- Event payload shape for reasons agreed for reducers/bundles. Done
  (`schema/chunk_reason.md`).
- Folding ranges documented as optional spans; symbols/structure lead chunking.
  Done.
