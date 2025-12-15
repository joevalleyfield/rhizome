# Interactive Editing Porcelain (TUI + Future Clients)

- Category: Porcelain / Projections
- Depends on: llm_lsp_coherence_boundary.md,
  `docs/tasks/closed/split_join_provenance.md`, lsp_projection.md,
  semantic_chunking_arc.md
- Enables: tui_porcelain_client.md, notebook/editor embedding, provenance-rich
  editing flows

## Goal

Plan the cross-porcelain editing contract (shared surface for TUI, notebook, and
editor clients) so interactive edits go through append-only events, reload
projections on demand, and stay aligned with BackboneGraph reducers and the
bundle pipeline.

## Deliverables

- Minimal shared porcelain surface definition: event writer for edits (chunk
  mutation, split/join, annotations), projection reload hooks, recompute
  triggers.
- Editorial affordances enumerated: inline chunk edits, template-derived task
  creation, annotations, projection refresh—bounded by chunk/definition/
  annotation ontology.
- Dependency notes tying porcelain behavior to stable chunk model, LSP/LLM
  boundary, and deterministic recompute path; clarify this is the contract all
  clients implement.
- Exit criteria for readiness to wire TUI (see tui_porcelain_client.md) and
  companion clients without adding new persistent node types.

## Contract Skeleton (draft)

- Inputs: `chunk_created` / `chunk_replaced` (with `semantic_role` + `reasons`),
  annotation events, bundle acceptance outputs.
- Editing ops (all emit events; no direct file writes):
  - Chunk edit: update text for a chunk_id; preserves identity + reasons.
  - Split/join: emit `chunk_replaced` with lineage metadata.
  - Relabel: adjust `semantic_role` (e.g., section ↔ callout) with provenance.
  - Accept external spans: ingest LSP/documentSymbol spans via preferred role +
    reason; reject on validation failure (same-role overlap, chunk_id reuse).
- Reload: porcelain requests recompute via recompute gate hooks; blocks until
  validated batch replay succeeds or returns failure with event ids.
- Preview: optional “dry-run” mode to run validation/chunking without log
  mutation (for LLM rewrites).

## Editor Affordances (draft)

- Inline chunk editing with immediate event emission + queued recompute.
- Task/node creation from templates bound to chunk positions.
- Annotation attach/detach (comments, TODOs) that respect identity model.
- Projection refresh command to reconcile local view with latest SnapshotId.

## Dependencies / Constraints

- Stable chunk model (span-as-attribute, identity via content + origin).
- LSP/LLM boundary: pyright no-op spans tolerated; pylsp/marksman preferred; LLM
  rewrites go through preview + validate before apply.
- Recompute gate provides debounced batch replay and validation.

## Exit Criteria

- Porcelain contract documented with event types, validation rules, and reload
  expectations.
- Reference flow for TUI wiring: edit → event → recompute request → snapshot
  refresh.
- Trust boundary task can reference this contract for authn/authz and audit.

## Implementation breadcrumbs

- API helper:
  `rhizome.porcelain.reload.emit_and_recompute(log_path, events, preview=False, quarantine=Path)`
  wraps the recompute harness with provenance checks and returns snapshot_id on
  success; use as the TUI’s reload call.
- CLI hook: use `python -m rhizome.tools.recompute --log events.jsonl --preview`
  (or with `--quarantine`) during manual runs.
- Trust guardrails: pass `allowed_actors` / `allowed_tools` when invoking the
  helper (or `--allow-actor` / `--allow-tool` on the CLI) to enforce the
  porcelain trust boundary.
- Event emitters: `rhizome.porcelain.events` builds chunk edit/split/relabel
  payloads; `rhizome.tools.porcelain_emit` CLI emits a single edit and triggers
  recompute (preview/apply). TUI should wrap these emitters rather than
  constructing payloads ad hoc.
  - API convenience: `rhizome.porcelain.api.emit_edit` / `emit_relabel` expose
    preview/apply + allowlists/quarantine for direct client use.

## Status

- closed
  - Porcelain contract exercised end-to-end: `emit_edit`/`emit_relabel` emit
    chunk events with provenance, `emit_and_recompute` reloads projections with
    preview/apply paths, and TUI edits propagate doc identity + projection
    origin through the porcelain bridge.
  - Trust affordances wired for interactive clients (actor/tool/version env
    knobs, allowlists, quarantine); status line surfaces porcelain success or
    structured errors; identical edits are debounced with preview/apply split.
  - Tests cover trust propagation, refresh triggers, debounce, and preview vs
    apply; porcelain client task closed and trust boundary task tracks further
    authz hardening.
