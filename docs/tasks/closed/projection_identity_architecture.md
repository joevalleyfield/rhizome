# Projection & Identity Architecture (closed)

## Outcome

We established the projection/identity contract: anchor tuples (`origin`,
`path`, `anchor`) drive stable IDs and travel via `metadata.projection` /
`meta.projection_hints`. Markdown now tags nodes with `projection:markdown`,
carries `projection_hints` (slug/uuid), and uses anchor UUIDs for IDs. Identity
helpers live in `src/rhizome/projection/identity.py`; porcelain/bundle
acceptance propagate hints.

## Notes

- Deterministic ordering rules and reprojection semantics are captured in
  `schema/projection.md` and `schema/ARCHITECTURE.md`.
- Compatibility resolver supports projection UUID lookups in porcelain/bundle
  acceptance.
- Next surfaces can reuse the same anchor/uuid/slug pattern when flipping IDs.

## Follow-up (projection metadata polish)

- Bundle acceptance now prefers projection UUIDs when resolving edge endpoints,
  keeping apply resilient to id/uuid mismatches.
- Porcelain resolution and prompts surface projection hints (anchor/uuid/path)
  and accept projection UUIDs across CLI verbs.
- Viewer text/DOT gained an opt-in flag to show projection metadata on edges for
  debugging.
- Round-trip regression added for markdown accept → export → re-accept to ensure
  projection anchors persist.
