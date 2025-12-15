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

## Trigger Matrix (draft)

- Inputs:
  - `chunk_created` / `chunk_replaced` (split/join, LSP spans, heuristic chunks)
  - Porcelain edits that mutate chunk text or semantic_role
  - Bundle acceptance events that materialize new nodes/edges from projections
  - Notebook/editor/LLM rewrites flowing through porcelain contract
- Gating:
  - Batch within a short debounce window (e.g., 150–300 ms) and coalesce by
    doc_identity + projection_origin.
  - Reject/hold recompute if the batch contains validation failures (chunk_id
    reuse, same-role overlap) until the log is consistent.
  - Allow manual “force recompute” hook for recovery after a failed batch.
- Outputs:
  - Deterministic replay into BackboneGraph + projection cache
  - Stable ordering + deterministic `chunk_id` preserved across recomputes

## Orchestration Flow (draft)

1. Observe append-only log (or in-memory queue) for chunk/projection events.
2. Debounce + batch by document/projection; validate batch with
   `validate_chunks` before replay.
3. Apply batch via reducer into BackboneGraph snapshot; surface failures with
   provenance (event ids, reasons).
4. Emit reload signal to porcelain clients with SnapshotId/EpochId so UIs can
   re-render deterministically.
5. Record recompute metrics (latency, batch size, validation time) to feed perf
   gate follow-up.

## Porcelain Hooks (draft)

- Clients MUST emit edits as events (no direct file mutation); they MAY request
  recompute but MUST not bypass validation.
- Provide a `reload` RPC/command that blocks until the latest batch is applied
  or surfaces the validation failure.
- Expose a “preview only” mode that runs validation + chunking without applying
  to the append-only log (useful for LLM rewrites).

## Motivating functional tests (proposed)

- **Preview → apply batch in TUI:** Stage multiple edits in preview (no log
  mutation), then apply as one batch. Expect a single debounced recompute
  (queued → running → done), detail pane updates atomically to the applied
  Snapshot/Epoch, and cursor remains stable.
- **Cross-client coherence:** Apply an edit via CLI porcelain emit; TUI refresh
  (or auto-poll) requests reload through the gate and re-renders against the
  advertised Snapshot/Epoch. Expect no cursor churn, and status shows the
  reload origin/snapshot.

## Exit Criteria

- Trigger matrix documented and enforced in recompute harness (debounce +
  validation + batch replay).
- Porcelain clients (TUI first) can request reloads and receive deterministic
  snapshots with semantic_role + reasons intact.
- Failure reporting includes event ids and validation errors; force-recompute
  path documented for recovery.

## Status

- open
  - Current: recompute harness validates batches, enforces provenance/trust
    allowlists/quarantine, and returns snapshot/epoch; TUI/CLI call it for
    preview/apply and surface errors. RecomputeGate now batches per
    doc/projection, coalesces queued edits, and emits reload signals with
    snapshot metadata; covered by preview→apply and cross-client signal tests.
  - Gaps: shared debounce/backpressure defaults are minimal (gate is in-memory
    and optional); Snapshot/Epoch reload signals aren’t yet broadcast to other
    client processes; motivating TUI/CLI functional tests still to wire through
    the UI refresh loop.
  - Next: add gate/batching abstraction (debounce by doc/projection), emit
    reload signals with Snapshot/Epoch, and cover the two functional tests above
    to prove deterministic orchestration.
