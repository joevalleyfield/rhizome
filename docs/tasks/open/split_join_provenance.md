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
  and explicit provenance links (e.g., `chunk_replaced` with `replaces: []` and
  `semantic_role` carried forward).
- Reducer invariants for reassembling chunks into projections without identity
  drift; collision/overlap guardrails (no chunk_id reuse for divergent spans;
  overlap only when `semantic_role` differs).
- Identity-stable entity promotion/demotion policy tied to definition/instance/
  annotation ontology (no new node types).
- Fixture plan demonstrating split/join round-trips and provenance integrity
  (goldens under `tests/data/chunks/` for split/join scenarios; reuse overlap
  fixtures as overlap examples).

## Exit Criteria

- Split/join event rules captured (likely in `schema/event.md` next to
  chunk events), using `replaces` lineage to connect superseded chunk_ids.
- Reducer invariants documented for reassembly, collision handling, and
  overlap/nesting (aligned with `docs/chunk_semantic_roles_design.md`).
- At least one fixture plan enumerated for split/join (e.g., start from
  `sample_task_doc` chunks, split a section into paragraphs, join callout back
  into parent) with placement under `tests/data/chunks/`.
