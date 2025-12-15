# Enforcement Cut: Fence Event Log Direct Appends

- Category: refactor / enforcement
- Purpose: Remove projection authority by fencing the raw event-log CLI append
  path that bypasses porcelain validation/provenance.
- Scope: `rhizome.tools.event_log` append subcommand and any companion flows
  that write directly to the log without porcelain mediation.
- Authority removed: Direct JSONL log writes from the event-log tool; all event
  ingestion must route through porcelain apply/validation with provenance
  stamps, not raw append.
- Success signal: Event-log CLI can no longer mint or persist events directly;
  porcelain remains the sole gate to the canonical source-tree.

## Plan / Enforcement Cut

- Light audit identified the raw event-log append command as the cheapest
  remaining authority leak: it bypasses porcelain and provenance checks to write
  directly to `events.jsonl`.
- Execute a single irreversible cut to fence or remove this direct append path,
  enforcing porcelain-mediated ingestion instead.

## Outcome

- Event-log CLI append path now routes through porcelain `apply_batch`, stamping
  actor/tool/version provenance (defaulting to `event_log_cli`) before
  ingestion.
- Append responses return structured status; direct JSONL writes with missing
  provenance are no longer accepted.

## Exit Criteria

- Event-log CLI append path no longer writes directly to the log; it routes
  through porcelain validation/apply or is removed.
- Provenance requirements (actor/tool/version) enforced; no parallel persistence
  remains for event-log writes.
- Change is irreversible by intent; no fallback to direct append is left.

## Constraints / Discipline

- Single enforcement cut only; no batching or redesign of other tools.
- No weakening of existing invariants; porcelain gate and provenance remain
  mandatory.
- No additional sequencing or dependencies introduced by this task.

## Threading (registry and graph fields)

- file_id: enforcement_cut_event_log_append_fence
- human_title: Enforcement Cut: Fence Event Log Direct Appends
- origin: docs/tasks/open/projection_demotion_enforcement_loop.md
- path: docs/tasks/closed/enforcement_cut_event_log_append_fence.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: projection_alignment_canonicalization
- state: closed
