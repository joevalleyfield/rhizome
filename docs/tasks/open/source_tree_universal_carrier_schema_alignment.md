# Source-Tree Universal-Carrier Schema Alignment

- Category: Projections / Schema
- Depends on:
  - docs/design/source_tree_affordance_contract.md
  - docs/design/source_tree_schema_gap_xwalk.md
- Enables: universal source-tree representation, schema alignment with complete
  projection semantics

## Motivation

The affordance contract defines source-tree as a universal carrier with
best-effort, high intelligibility. Current schemas imply a scoped projection
limited to `projection:source_tree` nodes. This task aligns schema language with
the universal-carrier role without prescribing mechanics.

## Goal

Update source-tree schema documents to explicitly assert universal
representability and to remove or reconcile scoping language that conflicts with
that requirement.

## Deliverables

- Align `schema/source-tree-projection.md` with the universal-carrier contract.
- Align `schema/source_tree_conveyance.md` with universal representation and
  round-trip expectations across all node types.
- Preserve the non-normative nature of `schema/source_tree_conveyance.md` while
  making its scope explicit and consistent with universal representation.

## Acceptance Criteria

- The schemas state that every node type must be representable in the
  source-tree materialization.
- Scoping to `projection:source_tree` is either removed, reframed, or explicitly
  justified in a way that does not contradict universality.
- Round-trip language reflects universal preservation of representable
  information, not projection-scoped behavior.

## Non-Goals

- No implementation changes.
- No new projection formats or roles.
- No changes to synchrony behavior or boundary enforcement.
