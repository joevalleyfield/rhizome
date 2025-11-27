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

## Acceptance
The contract is clear enough that:
- notebook semantics can rely on it,
- tooling can attach metadata to nodes without ambiguity,
- reducers can maintain stable annotation order deterministically.

## Progress
- Drafted `schema/annotation.md` defining envelope, addressing, ordering, projection hints, and mutation vocabulary.
- Extended `schema/node.md` metadata with annotation role/state/thread, projection hints, ordering, and lineage hooks.
- Added annotation event types and metadata support to `schema/event.md`.

## Follow-ups / Dependencies
- Update fixtures/log generators and viewers to emit `meta.order` as the mapping shape (`position`/`key`) only; drop legacy integer handling once downstream consumers migrate.
- Align snapshot/view goldens with the new annotation metadata shape after the mapping-only change.
- Reducer/tests already accept both int and mapping; removing the shim depends on refreshing legacy logs (`tests/data/events/*.jsonl`) to the new format.
