# Source-Tree Node Kind Stability Enforcement

- Category: Projections / Materialization
- Depends on:
  - docs/design/source_tree_affordance_contract.md
  - docs/design/source_tree_fallback_representation.md
- Enables: faithful node-kind preservation in the source-tree surface

## Motivation

Annotations are not payload carriers. Treating annotations as a fallback for
non-annotation node payloads violates node-kind stability and obscures semantic
intent.

## Goal

Ensure the source-tree projection never retypes non-annotation nodes as
annotations for materialization or fallback representation.

## Deliverables

- Audit materialization and planning paths for any conversion of non-annotation
  nodes into annotation nodes.
- Add explicit refusals or diagnostics where a payload cannot be materialized
  in a native form, without retyping the node.
- Document node-kind stability expectations in source-tree projection docs if
  absent.

## Acceptance Criteria

- Source-tree materialization preserves node type for all nodes.
- No fallback path uses annotations as a generic carrier for other node kinds.
- Representation gaps are surfaced explicitly rather than hidden by retyping.

## Non-Goals

- No changes to annotation semantics.
- No new node types or projection formats.
