# Recompute Orchestration Gate

- Category: Pipeline / Projections
- Depends on: identity_snapshot_epoch_plan.md (closed),
  task_graph_publication_gate.md (open), semantic_chunking_arc.md
- Enables: tui_porcelain_client.md, interactive_editing_porcelain.md,
  chunk_conflict_policy.md

## Goal

Define deterministic recompute orchestration across porcelain clients (TUI, CLI,
automation) including trigger points, debouncing/backpressure, and failure
handling so projection reloads remain consistent and provenance-safe.

## Deliverables

- Trigger matrix: which events (append-only edits, chunk mutations, split/join)
  cause recompute; gating rules; batching/debouncing policy.
- Orchestration flow that aligns BackboneGraph reducers with bundle pipeline,
  including retry/failure visibility.
- Hooks/expectations for porcelain clients to request reloads without violating
  determinism or identity invariants.
- Exit criteria for integrating porcelain clients into the recompute loop.
