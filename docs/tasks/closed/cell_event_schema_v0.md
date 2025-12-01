# Notebook Cell Event Schema v0 — Closed

## Outcome

Cell event schema and reducer alignment are in place:

- `schema/cell_event.md` documents create/update/delete/execute shapes, metadata
  keys, and execution outputs with examples.
- Reducer projects `cell_*` events into annotation nodes with
  order/tags/execution history.
- Fixtures/tests under `tests/notebook/cell_events/` replay schema examples and
  snapshot parity (`test_cell_replay_snapshot.py`).

## Notes

- `metadata.order` uses mapping form; tags include notebook/projection tags.
- Unknown fields are ignored for forward compatibility; execution append is
  deterministic by event order.
- `projection_hints` + UUID/slug patterns can extend to other projections when
  they emit cell events.
