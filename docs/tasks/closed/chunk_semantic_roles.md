# Chunk Semantic Roles & Overlap

- Category: Projections / Chunking / Schema
- Depends on: `docs/tasks/closed/chunked_content_model.md`,
  semantic_chunking_pipeline.md, chunk_reason_schema.md
- Enables: split_join_provenance.md, llm_lsp_coherence_boundary.md,
  interactive_editing_porcelain.md

## Goal

Separate _derivation evidence_ (how a chunk was produced) from its _semantic
role_ (what interpretive job it performs) so overlapping chunks are first-class,
identity-based, and auditable. Preserve nesting/containment while allowing
intentional overlap for different semantic windows and future summaries.

## Deliverables

- Schema update for chunk events (e.g., `chunk_created`) to:
  - keep `reasons[]` for derivation evidence (already present, with provenance),
  - add a `semantic_role` block (name/kind, optional level) orthogonal to
    derivation (chunker now emits a basic role for symbol paths),
  - clarify span as an attribute, not identity.
- Invariants:
  - Nesting rules (containment edges) vs. overlap rules (allowed when semantic
    roles differ).
  - Span is an attribute; identity is content + projection origin; do not dedupe
    on span equality.
  - Explicit overlap/containment edges or metadata for projection outputs.
- Projection guidance:
  - Markdown/LSP projection MUST emit semantic roles (e.g., `section`, `list`,
    `callout`) separate from reasons.
  - Define how projections represent overlap vs. nesting in event payloads or
    edges.
- Design note (short) explaining derivation vs. semantic role, nesting vs.
  overlap, and why overlap is intentional/allowed; include future summary hook
  (see `docs/chunk_semantic_roles_design.md`).
- Tests/fixtures: include at least one overlapping-chunk case with distinct
  `semantic_role`s (integration-level, can reuse chunker with provided spans).
- Placeholder for summaries/compressions attached to chunk identity (no
  implementation yet).

## Approach

1. Schema sketch
   - Add `semantic_role` to chunk event payloads (name/kind, optional level,
     optional scope).
   - Keep `reasons[]` unchanged; ensure both can co-exist.
2. Invariants
   - Define containment/overlap semantics and validation expectations.
   - Specify when overlap is allowed (distinct `semantic_role`s) and when it is
     not (duplicate semantic role + identical span).
3. Projection updates
   - Describe how LSP/markdown projection populates `semantic_role` while
     emitting reasons from `documentSymbol`/heuristics.
   - Outline edge/event shape for overlap vs. nesting.
4. Documentation
   - Write a concise design note for contributors/Codex tying the above together
     and naming follow-on work for summaries attached to chunk identity.

## Exit Criteria

- Chunk schema updated with `semantic_role` alongside `reasons`.
- Invariants for nesting vs. overlap documented and scoped for projection/event
  validation.
- Projection guidance captured (how to emit roles + reasons; how to represent
  overlap/containment).
- Design note published with future-summary placeholder.
