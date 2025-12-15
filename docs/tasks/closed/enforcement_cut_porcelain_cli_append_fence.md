# Enforcement Cut: Fence Porcelain CLI Direct Appends

- Category: refactor / enforcement
- Purpose: Remove projection authority by fencing porcelain CLI append paths
  that wrote directly to the event log without porcelain validation/provenance.
- Scope: `src/rhizome/porcelain/cli.py` append helpers (rename/delete,
  source-tree apply proxy, bundle apply temp log, log append command).
- Authority removed: Direct append_events in porcelain CLI; all event emission
  now routes through porcelain apply_batch with provenance stamps.
- Success signal: Porcelain CLI cannot bypass porcelain validation; actor/tool/
  version provenance is stamped for all emitted events.

## Plan / Enforcement Cut

- Light audit identified porcelain CLI helpers as a remaining authority leak:
  they appended events directly to logs (rename/delete, bundle apply, log
  append) without provenance enforcement.
- Execute a single irreversible cut to route all porcelain CLI event writes
  through porcelain apply_batch with stamped provenance.

## Outcome

- Added porcelain apply helper that stamps actor/tool/version (default
  `porcelain_cli`) and routes all porcelain CLI event writes through
  apply_batch.
- Bundle apply, edit/rename/delete helpers, source-tree apply proxy, and log
  append now use the porcelain path; direct append_events removed.

## Exit Criteria

- No direct append_events remain in porcelain CLI; all routes use porcelain
  apply_batch with provenance.
- Change is irreversible by intent; no fallback to direct append persists.

## Constraints / Discipline

- Single enforcement cut only; no batching across other modules.
- No weakening of existing invariants; porcelain mediation and provenance remain
  mandatory.
- No additional sequencing or dependency wiring introduced by this task.

## Threading (registry and graph fields)

- file_id: enforcement_cut_porcelain_cli_append_fence
- human_title: Enforcement Cut: Fence Porcelain CLI Direct Appends
- origin: docs/tasks/open/projection_demotion_enforcement_loop.md
- path: docs/tasks/closed/enforcement_cut_porcelain_cli_append_fence.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: projection_alignment_canonicalization
- state: closed
