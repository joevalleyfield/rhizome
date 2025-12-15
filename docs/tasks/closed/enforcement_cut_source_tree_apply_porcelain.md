# Enforcement Cut: Fence Source-Tree Apply Direct Appends

- Category: refactor / enforcement
- Purpose: Remove projection authority by fencing the source-tree CLI apply path
  that writes directly to the event log without porcelain validation.
- Scope: `rhizome.tools.source_tree` apply mode; planning output unaffected.
- Authority removed: Direct append_events from source-tree apply; all emitted
  events must flow through porcelain validation with provenance stamps.
- Success signal: Source-tree apply no longer writes to the log directly; it
  routes through porcelain apply_batch with actor/tool/version provenance.

## Plan / Enforcement Cut

- Light audit identified the source-tree CLI apply path as the next cheapest
  authority leak: it bypasses porcelain and provenance enforcement to append
  directly to `events.jsonl`.
- Execute a single irreversible cut to fence this path through porcelain
  apply_batch, stamping provenance and rejecting raw appends.

## Outcome

- Source-tree CLI apply now stamps actor/tool/version (default `source_tree`)
  and routes events through porcelain `apply_batch`, returning structured
  status.
- Direct append_events path removed; unstamped writes are rejected by porcelain
  validation.

## Exit Criteria

- Source-tree CLI apply uses porcelain apply_batch; no direct append_events or
  unstamped writes remain.
- Provenance (actor/tool/version) is required and enforced; no parallel
  persistence path exists for source-tree projection.
- Change is irreversible by intent; no fallback to direct append persists.

## Constraints / Discipline

- Single enforcement cut only; no batching or redesign of unrelated tools.
- Do not weaken existing invariants; porcelain mediation remains mandatory.
- No sequencing or dependency wiring introduced by this task.

## Threading (registry and graph fields)

- file_id: enforcement_cut_source_tree_apply_porcelain
- human_title: Enforcement Cut: Fence Source-Tree Apply Direct Appends
- origin: docs/tasks/open/projection_demotion_enforcement_loop.md
- path: docs/tasks/closed/enforcement_cut_source_tree_apply_porcelain.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: projection_alignment_canonicalization
- state: closed
