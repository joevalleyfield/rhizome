# Chunk Conflict Policy

- Category: Substrate / Provenance
- Depends on: `docs/tasks/closed/chunked_content_model.md`,
  split_join_provenance.md,
  semantic_chunking_pipeline.md
- Enables: llm_lsp_coherence_boundary.md, interactive_editing_porcelain.md,
  recompute_orchestration_gate.md

## Goal

Specify deterministic conflict resolution and merge semantics for chunk-level
edits (LSP- and LLM-originated), including concurrent split/join operations,
without expanding ontology or compromising provenance.

## Deliverables

- Conflict detection rules for overlapping chunk edits and split/join races;
  policy for resolution (ordering, last-writer, or explicit rejection).
- Provenance expectations: how conflicts are represented in the event log and
  how reducers replay them deterministically.
- Guardrails for identity stability during conflict resolution (no silent chunk
  id reuse or loss).
- Fixture/test plan describing canonical conflict scenarios and expected
  outcomes.
