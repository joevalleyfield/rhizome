# Source-Tree Base Snapshot Bootstrap Policy

- Category: Projections / Reconciliation
- Depends on:
  - docs/tasks/open/source_tree_base_snapshot_affordance.md
- Enables: explicit behavior when no base snapshot exists

## Motivation

Base-aware reconciliation requires a base snapshot. The system must define what
to do when no prior source-tree snapshot exists.

## Goal

Choose and encode the bootstrap policy for source-tree reconciliation when the
base snapshot is missing.

## Deliverables

- Decide whether to refuse, require privileged mode, or treat the operation as
  create-only when no base snapshot exists.
- Document and implement the chosen policy.

## Acceptance Criteria

- Base snapshot absence results in a deterministic, explicit behavior.
- The behavior is documented and consistent with completeness semantics.

## Non-Goals

- No changes to node types or projection formats.
