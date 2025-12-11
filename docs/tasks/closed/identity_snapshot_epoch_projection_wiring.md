# Identity Snapshot/Epoch — Projection Identity Wiring

- Category: Identity / Provenance
- Depends on: ../closed/identity_snapshot_epoch_projection_survey.md
- Enables: identity_provenance_upgrade.md

## Goal

Propagate snapshot/epoch identity metadata to remaining projections/CLIs so
canonical SnapshotId/EpochId visibility is consistent and rewrite resolution is
available across surfaces.

## Targets & Plan

- `tools/snapshot.py` (`save`, `view`): print canonical SnapshotId and optional
  resolved id (rewrite manifests) alongside outputs; add a `--manifest` flag
  where appropriate.
- `tools/source_tree.py` (apply + `--snapshot`): emit SnapshotId when writing
  snapshots; optional manifest resolution.
- `tools/viewer.py` and TUI: display snapshot/epoch identity in status/debug
  panes if a snapshot is loaded; keep optional to avoid UI churn.
- Bundle/task instance exports (if they emit snapshots or link to them): ensure
  provenance displays include SnapshotId and resolved SnapshotId.

## Deliverables

- Updated CLIs/TUI to surface SnapshotId/EpochId and, where relevant, resolved
  IDs via rewrite manifests.
- Tests/fixtures adjusted where identity metadata is added (additive only).
- Short notes in the identity plan or relevant docs indicating coverage.

## Exit Criteria

- Snapshot/epoch identity visibility matches across projections/CLIs.
- Additive changes only; no regressions to existing behaviors.
- Ready for provenance upgrade work to assume resolver-aware surfaces.

## Progress

- CLI surfaces (`snapshot`, `source_tree`, `viewer`, porcelain) print SnapshotId
  and resolved IDs when manifests provided.
- TUI snapshot source now displays SnapshotId in the status line and derives it
  from canonical bytes on load.
- Remaining: assess bundle/task-instance exports for snapshot identity exposure
  (additive provenance only).
