# Canonical Graph Serialization Disambiguation

- Category: docs / terminology
- Outcome: explicit distinction between canonical graph truth, snapshot
  serialization, and any on-disk canonical node representation
- In scope: architecture/design docs and schema docs that define canonical
  serialization or persistence
- Out of scope: changing canonicalization rules, schema versions, or storage
  implementations
- Success signal: readers can identify which artifact is authoritative and
  which are derived without inference

## Goal

Clarify what "canonical serialization" means in Rhizome and how it relates to
snapshots, node files, and source-tree materialization.

## Context

Multiple documents refer to "canonical" serialization in ways that appear to
overlap or conflict:

- `schema/ARCHITECTURE.md` describes "canonical YAML node files" as part of
  storage.
- `schema/canonical_snapshot_serialization.md` defines canonical bytes used for
  SnapshotId/EpochId.
- `schema/snapshot.md` defines a JSON snapshot shape aligned with viewer output.
- `docs/architecture_overview.md` mentions "canonical JSON serialization" and
  "deterministic serialization" for the canonical graph.
- `docs/design/architecture.md` frames filesystem artifacts as affordances, not
  authorities.

## Open questions

- What is the authoritative canonical serialization of the graph state:
  reducer snapshot bytes (`rh.canon.v1`), canonical node files, or something
  else?
- Are "canonical node files" a storage-internal format, or are they the same
  artifacts as the source-tree projection materialization?
- How should "canonical JSON serialization" in `docs/architecture_overview.md`
  be reconciled with `schema/canonical_snapshot_serialization.md` and
  `schema/snapshot.md`?
- Should snapshot JSON (viewer-aligned) be framed as derived, with canonical
  bytes reserved for hashing/identity only?
- Where should the canonical graph serialization live: `schema/` only, or also
  in architecture docs for visibility?

## Deliverables

- A short disambiguation section (or new note) mapping:
  - canonical graph truth
  - canonical snapshot serialization (hashing bytes)
  - snapshot JSON for viewing
  - canonical node file persistence (if distinct)
- Updates to the affected docs so the terms are used consistently.
