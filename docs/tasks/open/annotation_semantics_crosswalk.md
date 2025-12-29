# Annotation Semantics Crosswalk

- Category: Architecture / Semantics
- Depends on: docs/tasks/open/architecture_doc_alignment_and_retirement.md
- Enables: (none)

## Motivation

Annotation semantics appear across multiple docs and schemas. We need a focused
crosswalk to align "annotations are metadata only" with any projection- or
execution-specific usage.

## Goal

Crosswalk annotation semantics across:

- `schema/annotation.md`
- `schema/ARCHITECTURE.md`
- `docs/design/architecture.md`
- `docs/architecture_overview.md`
- projection schemas that emit or consume annotations

Identify conflicts, ambiguous uses, or gaps, and reconcile them into a single
coherent statement of annotation scope and limits.

## Deliverables

- A crosswalk document that maps each annotation claim to its source.
- A list of conflicts or gaps with proposed edits (docs only).
- Updates to docs/schemas to remove ambiguity about annotations as
  non-authoritative metadata.

## Acceptance criteria

- Annotation scope is consistent across all targeted docs.
- No document implies annotations can carry primary payload or replay-critical
  dependencies.

## Non-goals

- No behavior changes or code changes.
