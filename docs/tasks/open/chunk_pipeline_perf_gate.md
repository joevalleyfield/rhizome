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
  interactive acceptance.
- Fixture set for representative documents (small/medium/large) to profile
  segmentation, recompute, and projection reloads.
- Instrumentation/metrics plan for chunk pipeline hot paths (chunking, AST
  projection, reducer replay).
- Gate criteria: required perf signals before wiring porcelain clients for
  general use.
