# AST Projection (Ephemeral Editing Surface)

- Category: Projections / Editing
- Depends on: lsp_projection.md, semantic_chunking_pipeline.md
- Enables: `docs/tasks/closed/split_join_provenance.md`,
  llm_lsp_coherence_boundary.md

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

## Preliminary plan (lightweight, expandable)

- Sources:
  - Prefer tree-sitter or compiler-backed servers that expose concrete AST spans
    and node kinds; keep output transient.
  - LSP bridge: consume `documentSymbol` for structure; optionally request
    `documentLink`/`codeAction` to infer intent when AST is unavailable.
- Projection shape:
  - AST is a read-only lens; edits are translated into `chunk_created` /
    `chunk_replaced` with `semantic_role` indicating the AST node kind and
    `reasons` capturing AST provenance (tool/version/node_kind/range).
  - No AST nodes persisted; only chunk events and projection metadata survive.
- Reconciliation with LSP:
  - Prefer LSP document symbols as the primary span source; use AST spans to
    refine boundaries or add `semantic_role` detail when symbols are coarse.
  - On conflict, do not auto-merge; emit parallel chunks with distinct roles and
    provenance, or require user choice via porcelain contract.
- Open questions (explicitly deferred):
  - When to treat AST-derived structure as authoritative vs. advisory?
  - How to cache AST spans per doc/projection without breaking determinism?
  - Which languages merit AST integration first (Markdown+MyST? Python?) and
    what minimal fixtures we need?
