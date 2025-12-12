# Semantic Chunking Pipeline (LSP-First)

- Category: Substrate / Projections
- Depends on: `docs/tasks/closed/chunked_content_model.md`, existing LSP
  integration scaffolding
- Enables: lsp_projection.md, split_join_provenance.md,
  llm_lsp_coherence_boundary.md

## Goal

Establish a deterministic chunking pipeline that produces persistent chunk ids
from documents using LSP-first segmentation (document symbols as primary signal;
folding optional) with heuristic fallbacks (tree-sitter or indentation), aligned
to projection-specific policies. Every chunk carries at least one reason per the
chunk_reason schema and a `semantic_role` for intentional overlap where spans
coincide.

## Deliverables

- Policy for chunk segmentation precedence: LSP document symbols → optional
  folding spans → tree-sitter/indent fallback → last-resort heuristic
  boundaries, with deterministic tie-breaking.
- Clarify span as an attribute (identity is content + projection origin) and how
  `semantic_role` enables intentional overlap when spans coincide; surface
  containment vs overlap explicitly.
- Projection-specific chunking options (task docs, notebooks, conversations)
  documented and gated via config.
- Tests/fixtures plan for cross-environment determinism of chunk boundaries
  (golden chunk maps for sample docs).
- Event-layer expectations for chunk generation (append-only, no ontology
  expansion).
- Reference design notes for semantic roles/overlap:
  `docs/chunk_semantic_roles_design.md`.

## Approach

- Inputs: document identity + projection origin/path; feed through segmentation
  policy that prefers LSP folding ranges/symbols when available.
- Precedence:

1. LSP document symbols / explicit structure (e.g., headings) preferred, sorted
   deterministically; tie-break by start/end, then name. Emit symbol reasons
   (source=lsp).
2. Optional LSP folding spans (only when requested) to refine boundaries. Emit
   folding reasons (source=lsp).
3. Tree-sitter or indentation heuristic fallback (per file type), with
   deterministic chunk size thresholds; emit heuristic reasons.
4. Last-resort line-bounded heuristic to guarantee coverage; emit heuristic
   reasons.

- Output: ordered chunk list with spans, reasons (chunk_reason schema), hints
  (fold/symbol path), and deterministic `chunk_id` derived from the chunked
  content model rules.
- Projection-specific policies:
  - Task docs: prefer headings/sections; no overlap; full cover.
  - Notebooks: cell boundaries primary; inner folding secondary.
  - Conversations: message-level chunks; optional intra-message folding. Config
    via CLI flags or projection config file; defaults recorded in schema.
- Determinism:
  - Normalize line endings, strip trailing whitespace for hashing; freeze
    locale-sensitive sorts.
  - Reject non-deterministic provider output (e.g., missing LSP signal) by
    falling back rather than erroring.
- Fixtures/tests:
  - Golden chunk maps (`tests/data/chunks/*.json`) per projection type with
    hashes/ids.
  - Property check: reassembly from chunks equals source; IDs stable across
    reruns.
  - Regression case: compare LSP vs fallback outputs to ensure tie-breaks are
    stable and reasons emitted (symbol vs heuristic) match the path taken.
  - Include payloads in fixtures for readability; artifacts can omit payloads
    while preserving hashes/ids.
- CLI: `python -m rhizome.tools.chunker` yields deterministic chunks with
  symbols-first segmentation; JSON/text outputs support fixture generation.
  - Accepts preferred spans via `--spans` JSON, `--folding-ranges`, or
    `--lsp-mode symbols|folding` capture before falling back to heuristics.
  - Attempts automatic LSP capture when no spans are provided (default server:
    `marksman server`; override with `--lsp-server`, language via
    `--lsp-language-id`, or disable with `--no-lsp`). Folding ranges are
    optional; symbols/structure are the primary signal. Chunker now emits
    reasons on every chunk (LSP symbol/folding or heuristic fallback).
  - Helper:
    `python -m rhizome.tools.lsp_capture path/to/file.py > tests/data/lsp_folding/<name>.json`
    (defaults to stdio servers; `pylsp` works without extra flags) to record
    folding ranges for fixtures; store fixtures alongside the target source to
    keep language + content aligned.
  - Provenance: capture helper authored via Codex; LLM collaborator ChatGPT5.2
    assisted.

## Exit Criteria

- Segmentation policy documented with precedence, tie-breaks, and
  projection-specific rules (symbols/structure first, folding optional).
- Golden fixtures/tests committed (symbol, folding, overlap, split/join, and
  heuristic cases under `tests/data/chunks/` with integration coverage).
- CLI entry point available (`python -m rhizome.tools.chunker`) for generating
  chunk maps using the policy.
