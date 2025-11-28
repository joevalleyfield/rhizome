# Define Annotation Contract

## Goal
Define Rhizome’s universal annotation contract: how annotations attach to nodes, how they are addressed, projected, ordered, and mutated through the event log.

This contract becomes the backbone for notebook semantics, tooling, the reducer model, and all higher-order UI integration.

## Scope
- Formal definition of annotation node types (metadata-bearing, non-semantic).
- Attachment semantics: how annotations bind to definition-nodes and instance-nodes.
- Addressing rules (stable IDs, projection paths).
- Ordering rules (stable ordering for lists; deterministic merges).
- Minimal mutation vocabulary (create/update/delete).
- Event-schema alignment and projections.
- Reducer-path alignment (insertion points, canonical sort keys).
- Documentation of forward-compatibility expectations (without deprecation workflows).

## Artifacts
- `schema/annotation.md` (new).
- Additions to `schema/node.md`.
- Additions to `schema/event.md` (annotation payload vocabulary).
- Projection test suite scaffolding under `tests/reducer/annotations/`.
 - Reducer integration doc (`docs/tasks/open/annotation_reducer_integration.md`) and minimal hook in reducer core.

## Acceptance
The contract is clear enough that:
- notebook semantics can rely on it,
- tooling can attach metadata to nodes without ambiguity,
- reducers can maintain stable annotation order deterministically.

## Progress
- Drafted `schema/annotation.md` defining envelope, addressing, ordering, projection hints, and mutation vocabulary.
- Extended `schema/node.md` metadata with annotation role/state/thread, projection hints, ordering, and lineage hooks.
- Added annotation event types and metadata support to `schema/event.md`.
 - Reducer accepts annotation create/update/delete/reorder events and preserves `meta.order`.
 - Projection hints (including `slug`/`uuid`) flow through bundle acceptance/porcelain.

## Follow-ups / Dependencies
- `meta.order` is now mapping-only; any external/legacy logs that use integer order must be regenerated before replay.
- Align snapshot/view goldens with the new annotation metadata shape whenever external fixtures are refreshed.
 - Wire meta event handling (meta_attached/meta_detached) to honor annotation contract without breaking projection hints.
