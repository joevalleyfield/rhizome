# Source-Tree Carrier Universal Materialization

- Category: Projections / Materialization
- Depends on:
  - docs/design/completeness_model.md
  - docs/design/source_tree_affordance_contract.md
  - docs/design/source_tree_fallback_representation.md
- Enables: universal source-tree carrier output

## Motivation

The completeness model and affordance contract require the source-tree surface
to represent every node type. Current carrier materialization filters nodes by
`projection:source_tree` hints, which contradicts universal coverage.

## Goal

Remove source-tree carrier filters that exclude non-source_tree nodes so the
materialized carrier includes all representable nodes.

## Deliverables

- Eliminate `_is_source_tree_node` filtering in
  `src/rhizome/projection/source_tree_carrier.py` (or equivalent) so all nodes
  are considered for materialization.
- Define how fallback representation is chosen when a node lacks source-tree
  hints or native form.

## Acceptance Criteria

- Source-tree carrier materialization no longer skips nodes based on
  `projection:source_tree` tagging.
- Nodes without native source-tree hints are still represented via fallback
  forms.

## Non-Goals

- No change to event lift rules.
- No changes to projection role declarations.
