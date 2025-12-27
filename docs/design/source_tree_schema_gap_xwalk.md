# Source-Tree Schema Crosswalk

Purpose: capture gaps between the source-tree affordance contract and existing
schema documents, without prescribing fixes. This crosswalk is intended for
conversion into tasks after review.

## Inputs

- `docs/design/source_tree_affordance_contract.md`
- `schema/source-tree-projection.md`
- `schema/source_tree_conveyance.md`

## Gap Summary (By Affordance)

A1 — Totality

- `schema/source-tree-projection.md` scopes identity, tags, and emission to
  `projection:source_tree` nodes, which permits non-represented nodes to remain
  outside the source-tree surface.
- `schema/source_tree_conveyance.md` describes superset behavior but stops short
  of requiring universal representation.
- Result: contract requires universal representation; schemas imply a scoped
  surface.

A2 — Native Accessibility

- `schema/source-tree-projection.md` supports native file materialization for
  source_tree nodes, but does not claim this for all node types.
- `schema/source_tree_conveyance.md` is silent on native forms.
- Result: contract requires native forms where possible for all nodes; schemas
  are projection-scoped.

A3 — Stable, Human-Meaningful Naming

- `schema/source-tree-projection.md` defines deterministic anchors and paths,
  but does not require human-legible naming nor define how non-source_tree nodes
  are named.
- `schema/source_tree_conveyance.md` is silent on naming.
- Result: contract demands human-meaningful naming with UUIDs as last resort;
  schemas lack guidance outside source_tree nodes.

A4 — Metadata Adjacency

- `schema/source-tree-projection.md` enforces paired metadata + content layout
  for source_tree nodes.
- `schema/source_tree_conveyance.md` does not require adjacency.
- Result: contract requires adjacency for all payloads; schemas scope it to
  source_tree nodes.

A5 — Round-Trip Safety

- `schema/source-tree-projection.md` defines round-trip no-ops for source_tree
  projection only.
- `schema/source_tree_conveyance.md` states P → source-tree → P' should retain
  representable info, but does not declare universality or enforceability.
- Result: contract requires universal round-trip preservation; schemas imply
  projection-specific or partial guarantees.

A6 — Partial Intelligibility Is Acceptable

- Both schema docs allow awkward representation and prioritize conveyance over
  elegance, but only within the source-tree scope described.
- Result: aligned in spirit, but scope remains the unresolved point.

## Schema-Level Framing Gaps (Not Affordance-Specific)

- `schema/source-tree-projection.md` opens by calling the source-tree an
  authoritative editing surface while simultaneously requiring
  `projection:source_tree` tagging, which conflicts with universal-carrier
  affordances.
- `schema/source_tree_conveyance.md` positions the source-tree as a superset
  projection but does not bind that to a strict "every node type must be
  representable" requirement.

## Notes for Conversion Into Tasks

- Any conversion to tasks should explicitly decide whether to: (a) expand the
  schema to require universal representation, (b) introduce a separate
  universal-carrier projection, or (c) re-scope the affordance contract.
- The affordance contract currently treats universality as non-negotiable; this
  crosswalk assumes no weakening of that requirement.
