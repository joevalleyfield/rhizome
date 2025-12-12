# Chunk Pipeline Performance Gate

- Category: Reliability / Performance
- Depends on: `docs/tasks/closed/semantic_chunking_pipeline.md`,
  `docs/tasks/closed/lsp_projection.md`,
  ast_projection_ephemeral.md
- Enables: interactive_editing_porcelain.md, tui_porcelain_client.md

## Goal

Establish performance/scale guardrails for chunking + AST + projection reload
loops to ensure interactive porcelain use stays responsive and deterministic.

## Deliverables

- Target budgets for chunking/reload latency and memory use; thresholds for
  interactive acceptance. Initial measurements (local, marksman-free):
  - small (~120B): ~0.1ms chunk, ~0ms replay
  - medium (~19KB): ~2-4ms chunk, ~200ms replay
  - synthetic 100KB (no file persisted): ~15ms chunk, replay dominated by
    O(N^2) overlap validation (~73s for ~2.8k chunks); needs optimization.
  Working budgets: <500ms P95 chunking for small, <2s P95 medium, <5s large
  once overlap validation is optimized; memory <100MB incremental; adjust per
  platform as needed.
- Fixture set for representative documents (small/medium/large) to profile
  segmentation, recompute, and projection reloads (see `tests/data/perf/` and
  existing chunk fixtures).
- Instrumentation/metrics plan for chunk pipeline hot paths (chunking, AST
  projection, reducer replay).
- Gate criteria: required perf signals before wiring porcelain clients for
  general use.

## Exit Criteria

- Published perf budgets for chunking + projection reload (P95/P99 latency,
  memory caps) and failure modes using `tools/profile_chunk_pipeline.py` over
  `tests/data/perf/*.md` and existing integration sentinels.
- Fixture set enumerated (small/medium/large in `tests/data/perf/` plus existing
  task doc/notebook/conversation fixtures) with measurement harness
  (`python -m tools.profile_chunk_pipeline ...`); slow sentinel test documented
  (marksman-backed integration).
- Instrumentation plan (timers around chunker, LSP capture, reducer replay)
  specified; gate states defined for porcelain readiness.
