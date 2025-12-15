# Enforcement Cut: Fence Annotation Append Direct Persistence

- Category: refactor / enforcement
- Purpose: Remove projection authority by fencing annotation append flows that
  write directly to logs without porcelain validation/provenance.
- Scope: `rhizome.cli.annotation.append_annotation_event` (used by porcelain
  CLI); annotation node creation/persistence remains unchanged.
- Authority removed: Direct append_events for annotation_created; emitted events
  must route through porcelain apply with provenance stamps.
- Success signal: Annotation append no longer writes directly to JSONL logs; it
  emits porcelain-mediated batches with actor/tool/version provenance only.

## Plan / Enforcement Cut

- Light audit identified annotation append as the next cheapest authority leak:
  it appends annotation_created events directly to `events.jsonl` with optional
  actor and no provenance enforcement.
- Execute a single irreversible cut to fence this path through porcelain
  apply_batch, stamping provenance and rejecting raw appends.

## Outcome

- Annotation append now stamps actor/tool/version (default `annotation_cli`) and
  routes through porcelain `apply_batch` with allowed actor/tool gates; direct
  append_events path removed.
- Porcelain annotation CLI reuses the fenced path without behavior change for
  callers beyond provenance/validation.

## Exit Criteria

- Annotation append uses porcelain apply_batch; no direct append_events remains.
- Provenance (actor/tool/version) enforced for annotation events; no parallel
  persistence path survives.
- Change is irreversible by intent; no fallback to direct append persists.

## Constraints / Discipline

- Single enforcement cut only; no batching with other tools or projections.
- Do not weaken existing invariants; porcelain mediation and provenance remain
  mandatory.
- No sequencing or dependency wiring introduced by this task.

## Threading (registry and graph fields)

- file_id: enforcement_cut_annotation_porcelain
- human_title: Enforcement Cut: Fence Annotation Append Direct Persistence
- origin: docs/tasks/open/projection_demotion_enforcement_loop.md
- path: docs/tasks/closed/enforcement_cut_annotation_porcelain.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: projection_alignment_canonicalization
- state: closed
