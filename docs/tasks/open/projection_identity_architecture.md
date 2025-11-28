# Projection & Identity Architecture

## Goal
Establish the architectural rules for how source artifacts (Markdown, notebooks,
flowspecs, external tools) project into the canonical Node/Edge/Event graph —
with identity stability and reversibility at the center. Projection is upstream
of notebook integration and porcelain hardening.

## Non-goals
- UI coupling (no viewer/editor assumptions).
- Runtime/execution metadata (handled by event metadata + cell events).
- Branch/merge semantics beyond identity stability hooks.

## Core rules
- **Single projection contract:** Every importer implements the same interface:
  `load(source) -> projection_bundle`, `diff(old, new) -> events`, `apply(events)`.
- **Identity first:** IDs derive from projection anchors, not human-readable
  names. Anchors are encoded via `metadata.projection` (events) and
  `meta.projection_hints` (nodes/annotations).
- **Deterministic reprojection:** Given the same source, the node/edge/event
  sequence is identical (ordering, IDs, payload shape). Given a modified
  source, unaffected anchors keep their IDs.
- **Stable ordering:** Lists are ordered by anchor path + explicit order key
  when present (`meta.order.position` / `key`), never by traversal side effects.
- **Separation of concerns:** Projection emits structural intent (node/edge
  mutations); reducers enforce DAG/ordering invariants; porcelain stays thin.

## Identity model
- **Anchor tuple:** `(origin, path, anchor)` carried in
  `metadata.projection` and mirrored in `meta.projection_hints`.
  - `origin`: projection name (`markdown`, `notebook`, `bundle`, `flow`).
  - `path`: source path/URI within the origin.
  - `anchor`: stable anchor inside the source (e.g., heading slug, cell UUID).
- **ID derivation:** `stable_uuid(namespace_for_origin(origin), f"{path}#{anchor}")`.
  - Namespace registry lives in `src/rhizome/ids.py` or
    `src/rhizome/projection/identity.py`.
  - Reprojection MUST reuse the same namespace inputs to keep IDs stable.
- **Tagging:** Projections MUST tag emitted nodes with a projection tag
  (`projection:<origin>`) and any domain tags (e.g., `notebook:<id>`).

## Projection contract (sketch)
- **Inputs:** Source artifact + optional prior snapshot/log for diffing.
- **Outputs:** Ordered events implementing one of:
  - `node_created` / `node_updated` / `node_deleted`
  - `edge_created` / `edge_deleted`
  - `annotation_*` for projection metadata overlays
  - `cell_*` when the projection is a notebook
- **Diffing:** Projections SHOULD emit minimal deltas: preserve IDs for unchanged
  anchors, delete only missing anchors, emit updates when content/metadata
  changed.
- **Reversibility:** Projection MUST be lossless: projection → events → reducer →
  snapshot → exporter yields the same structured source (ignoring formatting).

## Reprojection semantics
- Re-running a projection against unchanged sources MUST be a no-op at the event
  level (idempotent).
- Moving an anchor (e.g., heading reordered) SHOULD use `meta.order` updates,
  not delete/create.
- Changing a name/title SHOULD NOT change IDs; it is a content update.
- Cross-projection collisions (same anchor tuple) are illegal; projections MUST
  namespace anchors to avoid clashes.

## Canonical ordering rules
- Within a projection run, emit nodes sorted by `(origin, path, anchor)`.
- Emit edges after their referenced nodes.
- Emit annotation/meta events after structural events that establish targets.
- When order matters (lists), set `meta.order.position` to the stable index and
  include a `key` when the source provides one (e.g., heading slug).

## Artifacts to produce
- `schema/projection.md` (contract, anchor tuple, ID derivation, ordering).
- `ARCHITECTURE.md` addendum describing projection as the upstream spine.
- `src/rhizome/projection/identity.py` with helpers:
  - `projection_namespace(origin: str) -> UUID`
  - `anchor_uuid(origin, path, anchor) -> UUID`
  - `tag_for_origin(origin) -> str`
- Tests: golden reprojection fixtures in `tests/projection/` exercising
  same-source determinism and changed-anchor stability.

## Acceptance
- Same source → identical events, nodes, edges, snapshot.
- Source edits → only impacted anchors change IDs; ordering preserved via
  `meta.order`.
- Projection hints present in nodes/events; viewers and reducers can round-trip
  without guessing.

## Progress
- Projection anchors (`projection_hints` on nodes/annotations,
  `metadata.projection` on events) already exist; identity helpers and contract
  doc are pending.
