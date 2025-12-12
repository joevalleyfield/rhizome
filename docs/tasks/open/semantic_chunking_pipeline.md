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

## Approach

- Inputs: document identity + projection origin/path; feed through segmentation
  policy that prefers LSP folding ranges/symbols when available.
- Precedence:
  1. LSP folding ranges/symbols (sorted deterministically; tie-break by
     start/end, then name).
  2. Tree-sitter or indentation heuristic fallback (per file type), with
     deterministic chunk size thresholds.
  3. Last-resort line-bounded heuristic to guarantee coverage.
- Output: ordered chunk list with spans, hints (fold/symbol path), and
  deterministic `chunk_id` derived from the chunked content model rules.
- Projection-specific policies:
  - Task docs: prefer headings/sections; no overlap; full cover.
  - Notebooks: cell boundaries primary; inner folding secondary.
  - Conversations: message-level chunks; optional intra-message folding.
  Config via CLI flags or projection config file; defaults recorded in schema.
- Determinism:
  - Normalize line endings, strip trailing whitespace for hashing; freeze
    locale-sensitive sorts.
  - Reject non-deterministic provider output (e.g., missing LSP signal) by
    falling back rather than erroring.
- Fixtures/tests:
  - Golden chunk maps (`tests/data/chunks/*.json`) per projection type with hashes/ids.
  - Property check: reassembly from chunks equals source; IDs stable across reruns.
  - Regression case: compare LSP vs fallback outputs to ensure tie-breaks are
    stable.
  - Include payloads in fixtures for readability; artifacts can omit payloads
    while preserving hashes/ids.
- CLI: `python -m rhizome.tools.chunker` yields deterministic chunks with
  blank-line → bounded-line fallback while LSP integration is pending; JSON/text
  outputs support fixture generation.
  - Accepts preferred spans via `--spans` JSON or `--folding-ranges` (LSP
    folding ranges) before falling back to heuristics.
  - Attempts automatic folding-range capture via LSP when no spans are provided
    (default server: `marksman server`; override with `--lsp-server`, language via
    `--lsp-language-id`, or disable with `--no-lsp`).
  - Helper: `python -m rhizome.tools.lsp_capture path/to/file.py > tests/data/lsp_folding/<name>.json`
    (defaults to stdio servers; `pylsp` works without extra flags) to record
    folding ranges for fixtures; store fixtures alongside the target source to
    keep language + content aligned.
  - Provenance: capture helper authored via Codex; LLM collaborator ChatGPT5.2 assisted.

## Exit Criteria

- Segmentation policy documented with precedence, tie-breaks, and
  projection-specific rules.
- Golden fixture plan enumerated; initial fixtures committed for at least one
  task doc and one notebook/conversation.
- CLI or module entry point sketched (e.g., `python -m rhizome.tools.chunker`)
  for generating chunk maps using the policy.
