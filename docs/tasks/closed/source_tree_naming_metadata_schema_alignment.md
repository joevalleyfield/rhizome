# Source-Tree Naming and Metadata Adjacency Schema Alignment

- Category: Projections / Schema
- Depends on:
  - docs/design/source_tree_affordance_contract.md
  - docs/design/source_tree_schema_gap_xwalk.md
- Enables: human-meaningful naming and metadata adjacency across node types

## Motivation

The affordance contract requires stable, human-meaningful naming and metadata
adjacency for all representable node payloads. Current schemas define naming and
metadata layout only for source_tree-tagged nodes and do not address naming
expectations for other node types.

## Goal

Clarify schema language so naming and metadata adjacency requirements apply
across all node types represented in source-tree materialization.

## Deliverables

- Update `schema/source-tree-projection.md` to require human-meaningful naming
  (UUIDs as last resort) for all representable nodes.
- Update `schema/source-tree-projection.md` to state metadata adjacency applies
  to all payloads in source-tree materialization.
- Ensure `schema/source_tree_conveyance.md` reflects naming and adjacency as
  conveyance expectations where relevant.

## Acceptance Criteria

- Schemas define human-legible naming expectations for universal representation.
- Schemas define adjacency expectations for metadata vs payload files beyond
  source_tree-tagged nodes.

## Non-Goals

- No new naming algorithms or path normalization rules.
- No implementation changes.
