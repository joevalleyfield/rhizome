# Source-Tree Surface Placement Audit

Purpose: capture the current design alignment and the remaining placement
decisions for source-tree and canonical serialization. This is not normative.

## Current Design Position (Aligned)

- Filesystem structure is an affordance; it does not define identity or semantic
  authority (`docs/design/architecture.md`).
- Canonical serialization defines identity and is projection-agnostic
  (`schema/node.md`, `schema/canonical_snapshot_serialization.md`).
- Source-tree is a constrained serialization with affordance guarantees, never a
  semantic fallback (`docs/design/source_tree_serialization_contract.md`).
- Source-tree is a universal carrier surface, not scoped by tags
  (`schema/source-tree-projection.md`).

## Current Implementation Drift

- Source-tree materialization lives under `.rhizome/projections/source_tree/`,
  which makes the complete surface internal rather than user-visible.
- Canonical serialization has no explicit internal residency or auto-advance
  surface alongside source-tree.

## Underspecified Placement Rules

- Whether the source-tree surface should live outside `.rhizome` by default
  (e.g., `nodes/`) vs. be an internal carrier.
- Where canonical serialization should live (expected to be internal to
  `.rhizome`) and how it is advanced.
- Whether complete-projection synchrony requires advancing both the external
  surface and internal canonical serialization.

## Proposed Task Set (Next Actions)

1. Define projection placement policy for source-tree (user-visible surface vs.
   internal carrier).
2. Define canonical serialization residency inside `.rhizome`.
3. Define synchrony for dual surfaces (source-tree + canonical serialization).
