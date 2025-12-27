# Source-Tree Round-Trip Safety Schema Alignment

- Category: Projections / Schema
- Depends on:
  - docs/design/source_tree_affordance_contract.md
  - docs/design/source_tree_schema_gap_xwalk.md
- Enables: universal round-trip safety across node types

## Motivation

The affordance contract requires universal round-trip safety: materialized
content must preserve identity and provenance sufficiently to lift back into
events without semantic loss. Current schemas frame round-trip guarantees within
source_tree-tagged nodes or as a conveyance expectation without universal scope.

## Goal

Align schema language so round-trip safety is stated as a universal expectation
for all node types represented in the source-tree materialization.

## Deliverables

- Update `schema/source-tree-projection.md` to state universal round-trip safety
  expectations beyond source_tree-tagged nodes.
- Update `schema/source_tree_conveyance.md` to elevate round-trip preservation
  from a partial guarantee to a universal requirement for representable
  information.

## Acceptance Criteria

- Schemas express round-trip safety as a universal affordance of the source-tree
  projection.
- Language no longer implies that round-trip guarantees are scoped only to the
  source_tree projection subset.

## Non-Goals

- No new lift rules or projection mechanics.
- No implementation changes.
