# Projection & Identity Architecture (closed)

## Outcome

We established the projection/identity contract: anchor tuples (`origin`, `path`, `anchor`) drive stable IDs and travel via `metadata.projection` / `meta.projection_hints`. Markdown now tags nodes with `projection:markdown`, carries `projection_hints` (slug/uuid), and uses anchor UUIDs for IDs. Identity helpers live in `src/rhizome/projection/identity.py`; porcelain/bundle acceptance propagate hints.

## Notes

- Deterministic ordering rules and reprojection semantics are captured in `schema/projection.md` and `schema/ARCHITECTURE.md`.
- Compatibility resolver supports projection UUID lookups in porcelain/bundle acceptance.
- Next surfaces can reuse the same anchor/uuid/slug pattern when flipping IDs.
