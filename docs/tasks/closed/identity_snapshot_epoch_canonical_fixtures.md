# Identity Snapshot/Epoch — Canonical Fixtures & Determinism Checks

## Summary

- Established golden fixtures under `tests/data/canonical_snapshots/` for
  `rh.canon.v1` snapshots and epoch headers, including canonical bytes and
  expected IDs.
- Added determinism/drift tests in `tests/rhizome/test_canonical_snapshot.py`
  and a cross-environment check helper `scripts/check_canonical_fixtures.py`.

## Outcome

- Canonicalization drift will surface via fixtures/tests; fixtures are ready to
  gate projection wiring and storage work.
