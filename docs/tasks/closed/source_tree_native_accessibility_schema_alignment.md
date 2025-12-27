# Source-Tree Native Accessibility Schema Alignment

- Category: Projections / Schema
- Depends on:
  - docs/design/source_tree_affordance_contract.md
  - docs/design/source_tree_schema_gap_xwalk.md
- Enables: native file access for all representable node payloads

## Motivation

The affordance contract requires native accessibility: when a node payload has a
natural form, it should materialize in that form without Rhizome-specific
tooling. Current schemas only guarantee native file materialization for
source_tree-tagged nodes and are silent on broader scope.

## Goal

Clarify schema language so native accessibility applies to all representable
node payloads in source-tree materialization, not just source_tree-tagged nodes.

## Deliverables

- Extend or clarify `schema/source-tree-projection.md` to assert native
  materialization of representable payloads across node types.
- Ensure `schema/source_tree_conveyance.md` acknowledges native accessibility as
  part of "high intelligibility" for the source-tree surface.

## Acceptance Criteria

- Schemas explicitly state native materialization expectations where a natural
  form exists.
- The statements apply to universal source-tree representation, not only
  projection-tagged nodes.

## Non-Goals

- No changes to file format selection rules or extension mapping.
- No implementation changes.
