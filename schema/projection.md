# Projection Contract v0

This document defines the projection contract for mapping external sources
(Markdown, notebooks, bundles, tools) into Rhizome's canonical Node/Edge/Event
graph with stable identity and deterministic ordering.

## Anchor model

- Each projected entity is addressed by an **anchor tuple**:
  `(origin, path, anchor)`.
  - `origin`: projection name (e.g., `markdown`, `notebook`, `bundle`, `flow`).
  - `path`: source path/URI within the origin.
  - `anchor`: stable anchor inside the source (heading slug, cell UUID, etc.).
- Anchors travel in:
  - Event envelope `metadata.projection`: `{ origin, path, anchor }`
  - Node/annotation `meta.projection_hints`: `{ source: origin, path, anchor }`

### Projection metadata schema (validator)

- Required: `source`/`origin` (non-empty string). At least one must be present;
  tools normalize to the canonical key they emit.
- Optional strings: `path`, `anchor`, `slug`, `uuid`, `sheet`, `cell_path`,
  `thread`.
- Optional order block: `{ position: <int?>, key: <string?> }`.
- Unknown fields are rejected; validators return structured errors to callers
  instead of silently dropping keys.

## Identity rules

- IDs are derived from the anchor tuple using a deterministic namespace:
  `anchor_uuid(origin, path, anchor)` (see
  `src/rhizome/projection/identity.py`).
- Reprojection MUST reuse the same tuple to preserve IDs; name/title changes
  never change identity.
- Projection tags: nodes must include `projection:<origin>` plus any domain tags
  (`notebook:<id>`, `bundle:<id>`).

## Ordering

- Emitted nodes are sorted by `(origin, path, anchor)`.
- Edges follow their nodes.
- Lists within a projection use `meta.order.position` (and `key` when provided)
  instead of traversal side effects.

## Projection interface (sketch)

```text
load(source) -> projection_bundle
diff(old_bundle, new_bundle) -> [events]
apply(events) -> graph
```

- `diff` emits minimal deltas: preserve IDs for unchanged anchors; delete only
  missing anchors; update when content/metadata changes.
- `apply` is reducer-driven; projections MUST NOT bypass event emission.

## Reversibility

- projection → events → reducer → snapshot → exporter MUST round-trip to the
  same structured source (formatting differences allowed).
- Re-running projection against unchanged source MUST be a no-op (identical
  events).
- Chunk-producing projections MUST attach reasons per `schema/chunk_reason.md`
  so segmentation remains auditable. See symbol/heuristic fixtures in
  `tests/data/chunks/` for reference payloads.

## Compatibility

- Unknown projection hints are ignored, not errors.
- Projection namespaces are stable constants so multiple implementations can
  agree on IDs.
