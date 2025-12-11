# Semantic Chunking Pipeline (LSP-First)

- Category: Substrate / Projections
- Depends on: chunked_content_model.md, existing LSP integration scaffolding
- Enables: lsp_projection.md, split_join_provenance.md,
  llm_lsp_coherence_boundary.md

## Goal

Establish a deterministic chunking pipeline that produces persistent chunk ids
from documents using LSP-first segmentation (folding ranges, symbols) with
heuristic fallbacks (tree-sitter or indentation), aligned to projection-specific
policies.

## Deliverables

- Policy for chunk segmentation precedence: LSP signals → tree-sitter/indent
  fallback → last-resort heuristic boundaries, with deterministic tie-breaking.
- Projection-specific chunking options (task docs, notebooks, conversations)
  documented and gated via config.
- Tests/fixtures plan for cross-environment determinism of chunk boundaries
  (golden chunk maps for sample docs).
- Event-layer expectations for chunk generation (append-only, no ontology
  expansion).
