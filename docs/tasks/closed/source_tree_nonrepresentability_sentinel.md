# Source-Tree Non-Representability Sentinel

- Category: Projections / Source-tree / Diagnostics
- Depends on: docs/tasks/open/source_tree_serialization_operational_audit.md
- Enables: explicit loss handling, projection integrity

## Motivation

The contract requires explicit non-representability when a node cannot be
materialized without loss. The mechanical form is still undecided.

## Goal

Choose and document a sentinel form for non-representability, then implement it
in source-tree materialization and lift paths without tunneling through
annotations or filenames.

## Deliverables

- A documented sentinel form (file vs node vs registry entry) with location and
  structure.
- Materialization emits the sentinel when a node cannot be represented
  faithfully.
- Planner/lift logic detects and preserves the sentinel without inventing
  payload semantics.

## Acceptance criteria

- Non-representability is surfaced explicitly and consistently.
- Events can still be appended even when the projection is unsynchronized.
- Annotations are not used as payload carriers.

## Non-goals

- No new node kinds or projection types.
- No changes to canonical serialization bytes.

## Closure

- Status: closed
- Closed on: 2025-01-14
