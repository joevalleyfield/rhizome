# Identity Snapshot/Epoch — Projection Survey & Wiring Plan

- Category: Identity / Provenance
- Depends on: identity_snapshot_epoch_phase3_wiring.md
- Enables: per-projection wiring tasks (source_tree, notebook/conversation,
  bundle/task_instance, viewer, etc.)

## Goal

Inventory all projection entrypoints that emit snapshot-like payloads and plan
their upgrade to include canonical snapshot/epoch identity metadata using the
new `rh.canon.v1` module, without regressing existing outputs.

## Deliverables

- List of projection/CLI surfaces that produce snapshots or snapshot-adjacent
  payloads (e.g., source_tree, notebook/conversation, bundle/task_instance,
  viewer/debug outputs).
- For each target, a short wiring note describing:
  - Where to embed snapshot/epoch identity (and any schema/version tags).
  - Expected impact on fixtures/consumers.
  - Whether a dedicated task is required (file it if so).
- Updated dependencies/links to the spawned tasks (if any) so they can queue
  after P3.
- Survey findings:
  - `tools/snapshot.py`: add SnapshotId output to `save` and optional manifest
    resolution helper; keep `view` deterministic JSON/text outputs unchanged.
  - `tools/source_tree.py`: when `--snapshot` is used after apply, print
    SnapshotId (and resolved ID if a manifest flag is provided).
  - `tools/viewer.py` / TUI: display SnapshotId/EpochId in status/debug panes if
    a snapshot is loaded (optional, should not block UI).
  - Bundle/task instance exports: if they emit or link snapshots, surface
    SnapshotId/resolved SnapshotId in provenance displays; otherwise no change.
- Follow-up task filed: `identity_snapshot_epoch_projection_wiring.md` (depends
  on this survey; enables identity_provenance_upgrade.md).

## Exit Criteria

- Survey completed with a clear list of targets and wiring approach.
- Follow-up tasks exist and are linked; no ambiguity about scope.
- Mainline work can proceed knowing how/when remaining projections will adopt
  snapshot/epoch identity metadata.
