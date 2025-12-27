# Source-Tree Planner Universal Deletion

- Category: Projections / Planning
- Depends on:
  - docs/design/completeness_model.md
  - docs/design/source_tree_affordance_contract.md
- Enables: universal absence semantics in source-tree planning

## Motivation

The completeness model treats the source-tree surface as globally complete and
intent-bearing. Current planning only deletes nodes tagged as
`projection:source_tree`, which implies untagged nodes can disappear without
semantic effect.

## Goal

Remove deletion scoping that limits absence semantics to
`projection:source_tree` nodes so universal coverage holds.

## Deliverables

- Update `src/rhizome/projection/source_tree.py` to avoid gating deletions on
  `_is_source_tree_node` for nodes absent from the planned surface.
- Confirm derived structural edges remain source-tree-scoped while node absence
  semantics apply universally.

## Acceptance Criteria

- Source-tree planning treats missing nodes as deletion intent regardless of
  `projection:source_tree` tags.
- Edge deletion remains limited to source-tree structural edges.

## Non-Goals

- No new node naming or fallback policies.
- No changes to reducer semantics.
