# Split/Join Provenance Operations

- Category: Substrate / Provenance
- Depends on: `docs/tasks/closed/chunked_content_model.md`,
  semantic_chunking_pipeline.md,
  lsp_projection.md
- Enables: llm_lsp_coherence_boundary.md, downstream editing porcelain

## Goal

Define provenance-preserving split/join operations on chunks that maintain
stable identities where intended, support entity promotion/demotion, and keep
deterministic reducer invariants for chunk reassembly.

## Deliverables

- Event definitions for split/join with rules for chunk id reuse vs replacement
  and explicit provenance links.
- Reducer invariants for reassembling chunks into projections without identity
  drift; collision/overlap guardrails.
- Identity-stable entity promotion/demotion policy tied to definition/instance/
  annotation ontology (no new node types).
- Fixture plan demonstrating split/join round-trips and provenance integrity.
