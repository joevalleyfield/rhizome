# TUI as Porcelain Client (Event-Emitting)

- Category: TUI / Projections / Porcelain
- Depends on: identity_snapshot_epoch_plan.md,
  schema/canonical_snapshot_serialization.md, task_graph_publication_gate.md
  (pipeline gates), stabilized event model for tasks/annotations,
  interactive_editing_porcelain.md
- Enables: interactive task editing from TUI, projection reload-on-demand,
  provenance-rich mutations, later notebook/editor integrations; exercises
  interactive_editing_porcelain.md contract

## Goal

Evolve the Rhizome TUI from a snapshot-first viewer into a porcelain interface
that can emit append-only events (e.g., `update_task_body`, `create_task`,
`annotate_node`), trigger deterministic projection recomputation, and reload
projections on demand—while staying aligned with BackboneGraph reducers and the
bundle/pipeline contracts.

## Why It Matters

- Keeps the TUI in parity with other porcelain surfaces so edits share the same
  event log, provenance, and deterministic projections.
- Unlocks in-place task creation/editing from templates, inline annotations, and
  graph updates without leaving the TUI.
- Exercises the canonical serialization and identity plumbing end-to-end,
  proving the Markdown⇄Bundle pipeline is usable interactively.
- Lays groundwork for notebook/editor embedding and richer provenance capture.

## Deliverables

- Architectural shift note: viewer-only → event-emitting porcelain, describing
  the constraints (append-only events, deterministic recompute, identity
  preservation).
- Minimal TUI surface definition (implements the shared porcelain contract):
  - EventWriter porcelain in the TUI to emit scoped task/annotation events.
  - ProjectionLoader reuse/refactor to reload projections on demand after
    writes.
  - Recomputation trigger hook that preserves determinism and aligns with
    existing BackboneGraph reducer and bundle pipeline.
- Editorial affordances enumerated: edit tasks, create tasks from templates,
  annotate nodes inline, request projection refresh, optionally kick off
  recompute cycles.
- Dependencies called out: stable identity/projection layer, canonical
  serialization/bundle pipeline, event schema for task/annotation edits.
- Downstream enables noted: interactive editing flows, provenance-rich
  operations, eventual notebook integration.
