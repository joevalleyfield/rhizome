# Chunk Pipeline Perf Follow-Up

- Category: Reliability / Performance
- Depends on: `docs/tasks/closed/chunk_pipeline_perf_gate.md`
- Deferred: until projection-level timing data exists for chunking within a real
  recompute.
- Prioritize: when chunking exceeds 20% of end-to-end projection time.

## Goal

Optimize chunk replay/validation for large documents and establish
cross-platform perf baselines beyond the initial local measurements.

## Deliverables

- Refined overlap validation (or batching) to bring 100KB synthetic replay under
  target budgets (<5s) and reduce O(n^2) paths.
- Optional profiling runs on another host/platform to validate budgets or note
  variance.
- Decide whether to store a larger persisted fixture or rely on synthetic runs.

## Exit Criteria

- Replay/validation performance for large docs meets or approaches budgets with
  updated measurements recorded.
- Any remaining gaps documented with mitigation plan.
