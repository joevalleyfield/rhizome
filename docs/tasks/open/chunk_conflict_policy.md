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
  how reducers replay them deterministically (e.g., overlap allowed only when
  `semantic_role` differs; duplicate role + identical span rejected).
- Guardrails for identity stability during conflict resolution (no silent chunk
  id reuse or loss).
- Fixture/test plan describing canonical conflict scenarios and expected
  outcomes.

## Exit Criteria

- Enumerated conflict types:
  - overlapping spans with same `semantic_role` (reject or require explicit
    `chunk_replaced` lineage),
  - overlapping spans with different `semantic_role` (allowed; record overlap
    edge/metadata),
  - split/join races where `replaces` lineage collides.
- Replay policy documented: deterministic ordering, no chunk_id reuse for
  divergent spans, explicit rejection paths.
- Fixture plan: small doc with conflicting chunk proposals (LLM vs LSP) and
  expected reducer outcome (reject or accept with overlap) captured for tests.
