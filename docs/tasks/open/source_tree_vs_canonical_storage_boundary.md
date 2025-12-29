# Source-Tree Materialization vs Canonical Storage Boundary

- Category: docs / architecture
- Outcome: explicit boundary between source-tree projection materialization and
  any canonical storage representation of nodes/graph state
- In scope: `docs/design/architecture.md`, `schema/ARCHITECTURE.md`,
  `schema/node.md`, `schema/source-tree-projection.md`
- Out of scope: storage backend changes or projection behavior changes
- Success signal: docs no longer imply that the source-tree filesystem layout is
  the canonical storage format unless explicitly intended

## Goal

Resolve ambiguity about whether the source-tree surface is itself the canonical
node file store or a projection-derived affordance layered over canonical
storage.

## Context

- Architecture docs state filesystem structure is an affordance, not authority.
- `schema/ARCHITECTURE.md` and `schema/node.md` describe "canonical YAML node
  files" as a storage layer artifact.
- Source-tree docs describe materialized node files with paired metadata and
  content.

## Open questions

- Are canonical node files required to live inside the source-tree projection
  materialization, or can they be stored elsewhere?
- If canonical node files are distinct from source-tree materialization, what
  is the authoritative mapping between them?
- Does the source-tree projection emit canonical node files verbatim, or a
  human-friendly representation that merely preserves identity and payload?
- Should architecture docs explicitly state that source-tree materialization is
  derived from canonical storage, even if colocated in a workspace?

## Deliverables

- A clarified statement of the boundary between canonical storage and
  projection materialization.
- Updates to the affected docs to remove implied authority from filesystem
  layout while preserving canonical serialization guarantees.
