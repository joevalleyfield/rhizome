# Chunk Pipeline Performance Gate

- Category: Reliability / Performance
- Depends on: semantic_chunking_pipeline.md, lsp_projection.md,
  ast_projection_ephemeral.md
- Enables: interactive_editing_porcelain.md, tui_porcelain_client.md

## Goal

Establish performance/scale guardrails for chunking + AST + projection reload
loops to ensure interactive porcelain use stays responsive and deterministic.

## Deliverables

- Target budgets for chunking/reload latency and memory use; thresholds for
  interactive acceptance (e.g., <500ms P95 chunking for small docs, <2s P95 for
  medium, <5s for large; memory <100MB incremental).
- Fixture set for representative documents (small/medium/large) to profile
  segmentation, recompute, and projection reloads.
- Instrumentation/metrics plan for chunk pipeline hot paths (chunking, AST
  projection, reducer replay).
- Gate criteria: required perf signals before wiring porcelain clients for
  general use.

## Exit Criteria

- Published perf budgets for chunking + projection reload (P95/P99 latency,
  memory caps) and failure modes.
- Fixture set enumerated (e.g., existing task doc + notebook + conversation,
  plus larger markdown) with measurement harness; slow sentinel test documented
  (marksman-backed integration).
- Instrumentation plan (timers around chunker, LSP capture, reducer replay)
  specified; gate states defined for porcelain readiness.
