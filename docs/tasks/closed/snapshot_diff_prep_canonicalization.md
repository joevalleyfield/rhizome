# Snapshot Canonicalization Prep (Metadata Field Ordering)

## Status

Completed

## Goal

Lock down canonicalization rules for snapshot JSON metadata so that field-level
diffs are meaningful and tooling can safely build on snapshot stability.

## Motivation

Snapshot Diff UX depends on strict, predictable ordering of metadata fields.
Reducers already normalize structure, but metadata dictionaries need explicit
canonicalization rules and tests.

## Dependencies

- BackboneGraph output normalization (met).
- Projection metadata shape stable (met).
- Snapshot JSON structure stable (met).
- No dependency on annotation layer.

## Scope

- Define ordering rules for:
  - Node metadata fields
  - Edge metadata fields
  - Projection metadata blocks
- Validate presence/absence rules for optional fields.
- Write acceptance tests confirming full canonicalization across reducers.

## Out of Scope

- Diff UX itself (`snapshot_diff_ux.md`).
- Any porcelain or CLI diff commands.
- Annotation/provenance semantics.

## Acceptance

- Snapshot JSON is deterministic across replays.
- Metadata blocks sort in a well-defined, documented order.
- CI test: two snapshots produced from identical events differ only in UUIDs
  where expected, never in field order.
- Added `tests/snapshot/test_snapshot_canonicalization.py` to lock in canonical
  node metadata, projection hints, and edge projection ordering.
