# LSP / Lint Crosswalk

- Category: Projections / Diagnostics
- Depends on: semantic_chunking_pipeline.md, lsp_projection.md
- Enables: llm_lsp_coherence_boundary.md, split_join_provenance.md,
  interactive_editing_porcelain.md

## Goal

Define how LSP structure signals and linter/formatter findings coexist in
Rhizome: LSP for structure/navigation; lint/format for policy/opinion.
Diagnostics become events with provenance, not editor-only state.

## Deliverables

- Shared document model where LSP provides structure (symbols, folding,
  references) and linters supply policy (style, link/prose checks, rewrites).
- Finding schema (type, rule_id, range, severity, provenance) that accepts both
  LSP diagnostics and remark/markdownlint outputs as event payloads. (Example
  event payload in `schema/event.md` and fixture
  `tests/data/diagnostics/marksman_remark_events.json`.)
- Recommended provider pairings and defaults (Marksman + remark CLI; optional
  remark-language-server; myst-lsp only when directives are first-class).
- Integration order and config guidance for projection-aware clients and CI.

## Approach

1. Separate concerns
   - LSP: structure/navigation (symbols, folding ranges, links, incremental
     edits) → semantic anchors for projection.
   - Lint/format: policy/opinion (style rules, broken links, prose) → durable
     findings and optional rewrites.

2. Provider pairings
   - Default: Marksman (LSP) + remark CLI (lint/format) to keep LSP fast and
     deterministic while linting stays rich and opinionated.
   - LSP diagnostics path (opt-in): remark-language-server when diagnostics
     inline are required and Node latency is acceptable.
   - Niche: myst-lsp only if directives/roles map to graph entities; otherwise
     defer.

3. Diagnostics as events
   - Reduce LSP diagnostics (transient) and lint findings (durable) into a
     common event payload: `type`, `rule_id`, `range`, `severity`, `message`,
     `provenance` (tool+version). Sample reduction in
     `tests/data/diagnostics/marksman_remark_events.json`.
   - Attach findings to `DocumentNode` alongside structural symbols/links; keep
     editors as sinks, not sources of truth.

4. Integration order
   1. Wire Marksman as the Markdown LSP default for chunking/projection spans.
   2. Add remark CLI in CI and porcelain wrappers; export findings as events.
   3. Optional bridge: feed remark results into LSP diagnostics channel if a
      client needs inline signals.
   4. Defer VS Code MD server; treat pyright as protocol smoke test only for
      chunking (no spans by default).

## Exit Criteria

- Documented crosswalk and defaults published in `docs/tasks/open` and linked
  from the semantic chunking arc.
- Finding schema agreed and aligned with event payloads; sample fixtures showing
  Marksman symbols + remark findings reduced into events (see
  `tests/data/diagnostics/marksman_remark_events.json`).
- Chunker/projection docs call out Marksman as the structural source; pyright
  documented as a no-op for folding unless configured otherwise. (Docs updated
  in chunker/lsp projection README paths.)
- CI notes include remark CLI invocation and how to export findings into event
  logs or artifacts (e.g., `npx remark . --report json` or
  `npx markdownlint-cli2 README.md \"docs/**/*.md\"`).
