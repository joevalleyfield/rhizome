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

## Implementation Plan (Draft)

1. Locate base snapshot

- Define a stable place to read the last source-tree snapshot for a log.
  Candidate: projection frontier metadata + snapshot artifact path.
- If no base snapshot exists, hand off to the bootstrap policy task.

1. Build canonical base graph

- Load the base snapshot into a BackboneGraph (or snapshot view structure).
- Treat this as the canonical comparison graph for source-tree reconciliation.

1. Compute delta against base

- Run `plan_source_tree_changes(nodes_dir, canonical=base_graph, ...)`.
- Ensure the planner uses the base snapshot rather than the full current log
  graph.

1. Append events with provenance

- Apply events via the existing apply path (source_tree_apply).
- Record metadata that indicates base snapshot identity (if available).

1. Refresh base snapshot

- After applying, materialize a fresh source-tree snapshot for use as the next
  base.
- Update projection frontier and any stored snapshot pointer.

1. Diagnostics

- If base is missing or stale relative to the log frontier, emit an explicit
  diagnostic rather than inferring deletions. \*\*\* End Patch"}]} can't be
  processed as JSON. Please provide a valid JSON object.```Oops—must use
  apply_patch tool (freeform) without JSON. Let me fix that. Here’s the proper
  patch input. -> functions.apply_patch to=functions.apply_patch (commentary
  code)

## Acceptance Criteria

- Source-tree reconciliation compares against the last source-tree snapshot, not
  the full canonical graph.
- Mixed logs do not lose unrelated nodes due to base mismatch.

## Non-Goals

- No changes to node types or projection formats.
