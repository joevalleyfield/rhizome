# Identity Snapshot/Epoch Phase 1 — Central Seam (Node IDs Unchanged)

- Category: Identity / Provenance
- Depends on: identity_snapshot_epoch_plan.md
- Enables: identity_snapshot_epoch_phase2_primitives.md

## Goal

Confirm or introduce a single `rhizome.identity` seam for node ID generation
without altering UUID-backed behavior; eliminate stray direct uuid4/uuid5 calls.

## Deliverables

- `rhizome.identity` exposes the legacy node ID constructors (UUID4/UUID5) used
  by all call sites; no semantic changes.
- Audit and route any remaining UUID generation through this seam.
- Guardrail tests proving parity with prior node ID behavior.

## Exit Criteria

- Node IDs remain stable and unchanged; existing fixtures still pass.
- No direct UUID generation outside the identity seam.
