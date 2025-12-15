# Projection Demotion Enforcement Loop

- Category: refactor / governance
- Purpose: Execute a standing demotion loop to strip projection behaviors of any
  authority that conflicts with the canonical source-tree.
- Scope: Cross-cutting projection alignment/demotion actions; no feature or
  roadmap work.
- Invariants: Source-tree is sole canonical projection; derived lenses emit
  porcelain-mediated events only; no parallel persistence or identity minting
  outside the source-tree.
- Success signal: Authority-violating projection behaviors are removed/fenced
  via irreversible cuts and invariants re-baselined after each iteration.

## Goal

Provide a repeatable, authority-removing refactor loop that keeps projections
aligned to the source-tree canonicalization without adding sequencing or
planning baggage.

## Execute Loop

1. Light audit: identify current projection/tool workflows that imply authority
   or persistence outside the source-tree.
2. Select exactly one candidate violation for action.
3. Enforce via a demotion cut: remove or fence the violating behavior
   irreversibly (no parallel persistence, no authority reminting).
4. Re-baseline invariants: confirm source-tree authority and porcelain event
   routing remain intact.
5. Repeat from step 1.

## Exit Criteria

- Audits converge with no remaining projection behaviors implying authority
  outside the source-tree.
- All executed cuts are irreversible and documented within their respective
  change records.

## Constraints / Discipline

- One cut per loop iteration; no batching.
- Cuts remove authority only; no undo once landed.
- No sequencing, roadmaps, or dependency wiring introduced by this task.
- Task does not perform audits or implementation itself; it defines the
  enforcement loop.

## Progress

- Landed first cut: notebook bridge CLI now fenced through porcelain apply with
  stamped tool/version provenance; direct log writes removed. BDD parity now
  ignores provenance stamps while asserting content equivalence.
- Landed second cut: conversation bundle event mode now routes through porcelain
  apply_batch with actor/tool/version stamping; direct append_events path
  removed while structural mode remains read-only.
- Landed third cut: event-log CLI append path now stamps provenance and routes
  through porcelain apply_batch; raw JSONL writes without validation are
  rejected.
- Landed fourth cut: source-tree CLI apply now stamps provenance and routes
  events through porcelain apply_batch; direct append_events path removed.
- Landed fifth cut: flow build now stamps provenance and routes events through
  porcelain apply_batch; direct append_events path removed.
- Landed sixth cut: annotation append now stamps provenance and routes through
  porcelain apply_batch; direct append_events path removed.
- Landed seventh cut: provenance append now stamps provenance and routes through
  porcelain apply_batch; direct append_events path removed.
- Landed eighth cut: porcelain CLI append paths (rename/delete, bundle apply,
  log append) now stamp provenance and route through porcelain apply_batch;
  direct append_events removed.
- Latest audit: no remaining direct append_events outside recompute apply_batch;
  no enforcement cut executed this iteration.

## Threading (registry and graph fields)

- file_id: projection_demotion_enforcement_loop
- human_title: Projection Demotion Enforcement Loop
- origin: docs/tasks/open/projection_alignment_demotion.md
- path: docs/tasks/open/projection_demotion_enforcement_loop.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: projection_alignment_canonicalization
- state: closed

## Closure Note

- Audit converged with no remaining projection authority leaks outside the
  recompute porcelain gate; loop closed as standing policy.
- Re-open only if a new projection/tool introduces pressure or append_events
  appears outside the gate.
