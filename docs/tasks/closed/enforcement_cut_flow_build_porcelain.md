# Enforcement Cut: Fence Flow Build Direct Appends

- Category: refactor / enforcement
- Purpose: Remove projection authority by fencing the flow build path that
  writes events directly to logs without porcelain validation.
- Scope: `rhizome.flows.simple_flow.build_flow` (invoked via
  `rhizome.tools.flow build`); spec parsing and node instantiation remain.
- Authority removed: Direct append_events when building flows; emitted events
  must route through porcelain apply with provenance stamps.
- Success signal: Flow build no longer writes directly to JSONL logs; it emits
  porcelain-mediated batches with actor/tool/version provenance only.

## Plan / Enforcement Cut

- Light audit identified flow build as the next cheapest authority leak: it
  generates events from specs and appends directly to `events.jsonl` without
  provenance or porcelain gating.
- Execute a single irreversible cut to fence this path through porcelain
  apply_batch and stamp provenance; remove or block raw append_events.

## Outcome

- Flow build now stamps actor/tool/version (default `flow_instantiation`) on
  emitted events and routes them through porcelain `apply_batch`; direct
  append_events path removed.
- Porcelain validation enforces provenance; written events are replayed for
  callers rather than constructed via raw append.

## Exit Criteria

- Flow build emits events via porcelain apply_batch; no direct append_events
  remains.
- Provenance (actor/tool/version) enforced for flow-generated events; no
  parallel persistence path survives.
- Change is irreversible by intent; no fallback to direct append persists.

## Constraints / Discipline

- Single enforcement cut only; no batching with other tools or projections.
- Do not weaken existing invariants; porcelain mediation and provenance remain
  mandatory.
- No sequencing or dependency wiring introduced by this task.

## Threading (registry and graph fields)

- file_id: enforcement_cut_flow_build_porcelain
- human_title: Enforcement Cut: Fence Flow Build Direct Appends
- origin: docs/tasks/open/projection_demotion_enforcement_loop.md
- path: docs/tasks/closed/enforcement_cut_flow_build_porcelain.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: projection_alignment_canonicalization
- state: closed
