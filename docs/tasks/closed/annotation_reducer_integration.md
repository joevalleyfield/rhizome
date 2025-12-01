# Annotation Reducer Integration (closed)

## Outcome

Reducer integration is complete:

- `annotation_created/updated/deleted/reordered` handled with ordering
  preserved.
- Meta events (`meta_attached`) merge projection hints; detaches are treated as
  no-ops for identity safety.
- Tests cover reorder semantics and projection hint preservation.

## Notes

- `meta.order` must be a mapping; incompatible logs should be regenerated.
- Projection hints (`slug`/`uuid`/anchor) propagate through porcelain and bundle
  acceptance.
- Future work: extend meta event handling beyond projection hints if needed.
