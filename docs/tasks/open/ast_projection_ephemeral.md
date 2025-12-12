# AST Projection (Ephemeral Editing Surface)

- Category: Projections / Editing
- Depends on: lsp_projection.md, semantic_chunking_pipeline.md
- Enables: `docs/tasks/closed/split_join_provenance.md`, llm_lsp_coherence_boundary.md

## Goal

Provide an AST-based editing surface as an ephemeral projection (no persistent
AST nodes) that routes structural edits into deterministic chunk mutation
events.

## Deliverables

- Ephemeral AST projection contract: scope, lifetime, and alignment with
  chunk/definition/instance ontology boundaries.
- Mapping rules from structural edits (AST-driven) to chunk mutation events,
  preserving provenance and identity.
- Guardrails that forbid persistent AST storage; AST exists only as an editing
  lens feeding the event log.
- Test/fixture plan for AST-driven edits producing deterministic chunk changes.
