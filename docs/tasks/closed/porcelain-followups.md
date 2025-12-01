# Feature: Porcelain Follow-Ups (rename/delete/demos)

**Status:** Closed/Superseded  
**Superseded by:** annotation_provenance_edges.md **Tags:** porcelain, cli, ux,
bundles, flows

---

## Summary

Close the porcelain MVP and track follow-on UX polish:

- rename/delete operations with event emission
- richer demos (flow + bundle)
- small ergonomics (prompting, defaults) as they surface

---

## Scope

- `rhizome rename` (nodes + edges) with `node_updated` / `edge_created`
  semantics
- `rhizome delete` (safe removal) emitting `node_deleted` / `edge_deleted`
- Extend demos:
  - add flow/bundle combo walkthrough
  - show sublog replay via porcelain
- Keep docs/tests aligned (README, examples, Behave/pytest)

Out of scope:

- UI/notebook integrations
- Model-assisted primitives

---

## Rationale

Users have the porcelain basics; rename/delete and richer demos reduce friction
for day-to-day graph hygiene and bundle handoffs.

---

## Deliverables

- CLI commands: `rename`, `delete` (with safety checks)
- Updated demos under `examples/` (flow + bundle)
- Behave/pytest coverage for rename/delete and demos
- README/docs refreshed

---

## Notes

- Keep prefix matching opt-in; reuse interactive disambiguation.
- Ensure deletes respect DAG constraints and emit proper events.
- Bundle/flow demos should remain deterministic and small.
