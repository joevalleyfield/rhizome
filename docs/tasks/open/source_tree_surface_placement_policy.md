# Define Source-Tree Surface Placement Policy

- Category: Projection Policy / Surface Placement
- Depends on:
  - docs/design/source_tree_surface_placement_audit.md
  - docs/design/source_tree_serialization_contract.md
- Enables: consistent source-tree UX and synchrony enforcement

## Motivation

The source-tree is a complete, universal carrier surface, but its physical
placement is not explicit in the current design set. Implementation places the
surface under `.rhizome/`, which conflicts with the “filesystem as affordance”
model and with the source-tree schema’s `nodes/` examples.

## Goal

Define where the source-tree surface lives relative to `.rhizome` and when it is
user-visible by default.

## Deliverables

- A placement policy in:
  - `schema/source-tree-projection.md`
  - `docs/design/architecture.md`
- Explicit statement of default location (e.g., `nodes/` under the workspace
  root) vs. internal carrier mode.
- Early statement that this policy concerns only the source-tree surface;
  canonical serialization artifacts remain internal and non-authoritative for
  editing affordances.

## Acceptance Criteria

- Placement policy is explicit and non-contradictory across the listed docs.
- Source-tree placement is described as an affordance choice, not identity.
- Internal carrier mode is explicitly framed as exceptional (debug/transport),
  not the normative editing configuration, unless noted otherwise.

## Non-Goals

- No implementation changes yet.
- No changes to projection semantics or canonical identity rules.
