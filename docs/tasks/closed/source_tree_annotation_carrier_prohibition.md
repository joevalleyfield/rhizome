# Source-Tree Annotation Carrier Prohibition

- Category: Projections / Policy
- Depends on:
  - docs/design/source_tree_affordance_contract.md
  - docs/design/source_tree_fallback_representation.md
- Enables: explicit prohibition of annotation-as-carrier fallback

## Motivation

Annotations are not payload carriers. Using annotation bodies to carry other
node kinds is a semantic violation and must be prevented explicitly.

## Goal

Codify the prohibition against using annotations as a generic fallback
representation for non-annotation node payloads.

## Deliverables

- Add an explicit statement to the source-tree projection docs that annotations
  are not a fallback carrier for other node kinds.
- Audit projection code paths for any annotation-as-carrier behavior and flag
  them for correction.

## Acceptance Criteria

- Documentation explicitly disallows annotation-as-carrier fallback.
- Any code path that retypes nodes into annotations is identified and slated for
  correction.

## Non-Goals

- No immediate refactor of annotation usage outside source-tree.
