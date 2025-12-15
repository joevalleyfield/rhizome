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

## Wiring Plan (draft)

- Implement the interactive porcelain contract:
  - Event writer: emit chunk edit/split/join/relabel and annotation events with
    `semantic_role`, `reasons`, and provenance fields.
  - Reload hook: call recompute gate (debounced batch replay + validation) and
    block until SnapshotId/EpochId is returned or failure is surfaced.
  - Preview mode: dry-run validation/chunking without log mutation for LLM
    rewrites or risky edits.
- UI affordances:
  - Chunk list/outline from `chunk_created` events (symbols-first spans).
  - Inline edit/save triggers event emission; status pane shows recompute
    progress/failures.
  - Template-based task creation bound to chunk positions.
  - Annotation sidebar tied to node/chunk identities.
- Trust boundary integration:
  - Require provenance (actor/tool/version/session) on emitted events.
  - Offer “untrusted” mode that only previews and logs audit entries, no apply.
- Perf/sentinel:
  - Keep existing slow LSP integration test as a sentinel; surface latency in UI
    (chunking vs recompute) to catch perf regressions from
    `chunk_pipeline_perf_followup.md`.

## Implementation breadcrumbs

- Event emission + recompute:
  - API: `rhizome.porcelain.api.emit_edit` / `emit_relabel` (preview/apply,
    allowlists, quarantine) → wraps chunk emitters + recompute helper.
  - CLI: `python -m rhizome.tools.porcelain_emit edit|relabel ...` for manual
    smoke tests.
- Reload hook: `rhizome.porcelain.reload.emit_and_recompute` returns
  `snapshot_id` or structured error; surface in TUI status.
- Trust boundary: pass `allowed_actors` / `allowed_tools` into emit calls; use
  `--quarantine` for rejection audit trail.
- TUI bridge: `rhizome.porcelain.tui_bridge.submit_edit/submit_relabel` provide
  a minimal call surface the UI can invoke directly; return structured
  `snapshot_id`/error for display.
- Status wiring: surface `snapshot_id` on success; on failure, show the error
  from recompute/validation and leave the log untouched (preview). Placeholder
  keybindings `x` (preview edit) / `X` (apply) added in TUI; `e` toggles a
  minimal edit overlay for text/role input.

## Exit Criteria

- TUI porcelain design documented with event writer, reload hook, and preview
  flow aligned to recompute gate + trust boundary.
- Clear list of UI affordances and dependencies to guide implementation.
- Perf sentinel called out so future changes keep interactive latency
  acceptable.

## Status

- open
  - Preconditions: TUI interaction guardrails and trace logging are in place;
    document mode runs under identity guard to avoid projection drift.
  - Next: draft the concrete porcelain wiring spec (EventWriter surface +
    reload/recompute hook + trust boundary knobs) and map TUI affordances
    (preview/apply bindings, status feedback) to the existing
    `porcelain.tui_bridge` helpers.
  - Added env knobs for porcelain actor/tool/version, allowlists, and quarantine
    paths; edit submissions now pass doc identity/projection origin and trust
    boundary flags; preview/apply tests cover trust and refresh triggers.
  - Status: basic status-pane porcelain indicator added (snapshot/error); next
    consider debounced recompute and richer error surfacing.
