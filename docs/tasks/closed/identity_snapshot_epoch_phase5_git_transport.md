# Identity Snapshot/Epoch Phase 5 — Optional Git Transport

## Summary

- Added `src/rhizome/git_snapshot_transport.py` with optional Git blob transport
  helpers `write_snapshot_to_git` / `read_snapshot_from_git`, keeping SnapshotId
  semantic and storing a mapping under `.git/rhizome/snapshots/`.
- Uses `git hash-object` / `git cat-file` for storage without coupling identity
  to Git object IDs; divergent mappings are rejected.
- Tests in `tests/git/test_git_snapshot_transport.py` cover roundtrip, divergent
  mapping rejection, and missing mapping behavior using temp repos.

## Outcome

- Git transport is available as an optional dedupe/transfer path while JJ
  remains primary; SnapshotId semantics stay unchanged.
