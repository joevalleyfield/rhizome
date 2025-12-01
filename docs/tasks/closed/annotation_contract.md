# Annotation Contract (closed)

## Outcome

We defined the annotation contract and integrated it into the reducer:

- `schema/annotation.md` specifies addressing, ordering, projection hints, and
  mutation vocabulary.
- `schema/node.md` carries annotation role/state/thread, projection hints,
  order, and lineage hooks.
- `schema/event.md` includes annotation event types; reducer handles
  create/update/delete/reorder.
- `meta.order` is mapping-only; projection hints flow through porcelain/bundle
  acceptance.

## Notes

- Reducer preserves annotation ordering and projection hints; meta events now
  merge hints without erasing identity.
- Snapshot/view fixtures expect mapping-form `meta.order`; legacy integer-order
  logs need regeneration.
- Future meta handling can expand beyond projection hints; current detach is a
  no-op to protect identity.
