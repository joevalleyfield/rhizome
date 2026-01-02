# Define Dual-Surface Synchrony Contract

- Category: Projection Synchrony / Canonical State
- Depends on:
  - docs/design/source_tree_surface_placement_audit.md
  - docs/design/workspace_synchrony_invariant.md
- Enables: coherent auto-advance across surface + canonical storage

## Motivation

If source-tree is a user-visible complete surface and canonical serialization is
an internal identity carrier, the synchrony model must explain how both are
advanced together (or how desync is represented).

## Goal

Define whether complete-projection synchrony requires advancing both the
source-tree surface and canonical serialization, and how desync is surfaced.
Make the asymmetry explicit: source-tree is the editing authority; canonical
serialization exists to bound reconstruction cost and may lag.

## Deliverables

- Synchrony contract language in:
  - `docs/design/workspace_synchrony_invariant.md`
  - `schema/source-tree-projection.md`
  - `docs/design/source_tree_serialization_contract.md`

## Acceptance Criteria

- The synchrony model explicitly names both surfaces.
- Desync rules cover partial advancement (one surface updated, the other not).
- The contract describes the surfaces as synchronized but non-peer and
  non-symmetric, with canonical serialization allowed to lag.

## Non-Goals

- No new projection types.
- No implementation changes yet.
