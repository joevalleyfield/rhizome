# Source-Tree Base Snapshot Affordance

- Category: Projections / Reconciliation
- Depends on:
  - docs/design/architecture.md
  - docs/design/source_tree_affordance_contract.md
  - docs/design/completeness_model.md
- Enables: base-aware reconciliation for source-tree delta lifting

## Motivation

Source-tree deltas must be lifted against the correct base. Applying a
source-tree surface against the full canonical graph treats unrelated nodes as
missing and produces deletions that are artifacts of the wrong comparison set.

## Goal

Define and implement a base snapshot affordance so source-tree reconciliation
uses the last source-tree materialization as its comparison base.

## Deliverables

- Identify the base snapshot for source-tree reconciliation (e.g., last
  source-tree projection snapshot tied to the log frontier).
- Use the base snapshot to compute surface deltas, avoiding deletions of
  unrelated nodes.
- Surface diagnostics when no base snapshot is available (policy TBD).

## Acceptance Criteria

- Source-tree reconciliation compares against the last source-tree snapshot,
  not the full canonical graph.
- Mixed logs do not lose unrelated nodes due to base mismatch.

## Non-Goals

- No changes to node types or projection formats.
