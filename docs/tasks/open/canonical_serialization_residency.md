# Define Canonical Serialization Residency

- Category: Canonical Serialization / Storage Policy
- Depends on:
  - docs/design/source_tree_surface_placement_audit.md
  - schema/canonical_snapshot_serialization.md
  - schema/node.md
- Enables: explicit canonical storage contract

## Motivation

Canonical serialization is the persistence strategy for canonical state, but its
residency is not explicitly anchored inside the workspace. The design set
implies internal storage, yet no document makes that placement explicit.

## Goal

Declare where canonical serialization artifacts live (expected inside
`.rhizome`) and describe their role as internal, non-surface state that bounds
reconstruction cost without acting as an editing surface.

## Deliverables

- Placement language in:
  - `schema/node.md`
  - `schema/canonical_snapshot_serialization.md`
  - `docs/design/architecture.md`

## Acceptance Criteria

- Canonical serialization residency is explicit and consistent across docs.
- Placement is clearly distinguished from source-tree surface materialization.
- Canonical serialization is described as partial, compacted, regenerated, or
  lazily updated without becoming the canonical state itself.

## Non-Goals

- No changes to canonicalization rules or hash formats.
- No implementation changes yet.
