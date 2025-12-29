# Projection Identity Contract

Rhizome projections must agree on a single deterministic identity discipline so
log-derived nodes, structural bundles, and viewer surfaces stay in sync even as
source projections evolve. This file captures the invariants enforced by the
current adapters and reducer helpers.

## Anchor identity

Every projection origin (`conversation`, `notebook`, `source_tree`, etc.)
computes identifiers via the shared helper in
`rhizome.projection.identity.anchor_uuid`. The canonical tuple is
`(origin, path, anchor)`:

Terminology note: use `source_tree` for machine identifiers (origin, tags,
anchors) and "source-tree" in prose.

- `origin` is the projection namespace (e.g. `conversation`, `notebook`).
- `path` is the normalized workspace or transcript path.
- `anchor` is a local key (cell id, turn index, heading slug, etc.).

The helper applies `stable_uuid` inside a namespace derived from the origin so
any adapter targeting the same tuple will always generate the same UUID. This is
the foundation for mixed-projection equality checks and viewer reconciliation.

## Projection metadata invariants

Reducers, viewers, and adapters share a small projection metadata surface
(`projection_type`, `projection_source`, `projection_order`, `projection_id`,
`projection_hints`). The following invariants must hold for all projections:

1. `projection_type` identifies the projection family (e.g. `conversation`).
2. `projection_source` matches the canonical path/namespace for that origin.
3. `projection_order` is a strictly increasing integer stream within a source.
4. `projection_id` equals the anchor UUID for the `projection_id` tuple.
5. `projection_hints` mirror the anchor tuple and can include optional payload
   (`slug`, `uuid`) so viewers can trace annotations back to their origin.

Adapters should reuse the helpers in `rhizome.projection.metadata` and
`rhizome.projection.hints` to normalize these fields before emitting events or
structural bundles. Reducers (`rhizome.graph._apply_append_message_event`, the
notebook bridge, source-tree planner) assert these invariants on replay and
raise on violations.

## Edge identity

Projection edges also follow deterministic naming rules:

- Conversation `next` edges use
  `anchor_uuid("conversation", source, "<prev_order>-><order>")`.
- Notebook sequence edges reuse the per-session namespace so that re-bridging
  the same session produces the same edge IDs.
- Source-tree annotations tie edges back to file anchors (path + slug) via
  `anchor_uuid` or explicit UUID hints in `meta.projection_hints`.

This guarantees that structural bundles can be merged with event-mode logs
without id collisions, and that downstream views can compare
`deterministic_edges` across inputs.

## Enforcement strategy

- Each projection adapter should derive `projection_id` from the anchor tuple
  (never invent random UUIDs for nodes that are part of a projection).
- Reducers guard against out-of-order or mutated `projection_type` streams.
- Viewer equivalence tests (and future BDD scenarios) should reapply this
  contract by importing the same data through multiple paths and ensuring the
  resulting snapshots share node/edge order and identities.
- The reducer also tracks every `(origin, path, anchor)` tuple and raises a
  clear `ValueError` if the same tuple ever maps to two different UUIDs,
  ensuring aliases can be caught early when mixed logs are reprocessed.

The contract described here is intended to be precise enough for new projections
(e.g. Markdown, bundles, file bridges) to plug in without inventing new ID
schemes. Keep this document updated whenever a projection requests a new
identity helper or ordering guarantee.
