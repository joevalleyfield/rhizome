# Snapshot Semantics Alignment — Completed

## Outcome

Snapshot generation is aligned with the annotation/projection contract and
fast-open expectations.

- Defined snapshot schema and scope in `schema/snapshot.md` (what is
  captured/excluded, JSON shape, determinism).
- Snapshots preserve projection/annotation metadata on nodes and edges; viewer
  JSON matches snapshot shape.
- Round-trip coverage added for projection metadata preservation
  (`tests/snapshot/test_snapshot_projection_round_trip.py`).
- Snapshot CLI goldens remain valid; snapshot module (`src/rhizome/snapshot.py`)
  handles save/load/diff with projection hints.

## Notes

- Snapshots exclude UI-only/layout state and runtime artifacts; they are
  deterministic captures of reducer state.
- Matches viewer JSON ordering to keep fixtures stable.
