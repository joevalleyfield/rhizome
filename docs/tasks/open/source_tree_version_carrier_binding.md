# Bind Complete Source-Tree Projection to a Version Carrier

- Category: Projections / Materialization
- Depends on:
  - docs/tasks/open/automatic_complete_projection_advancement.md
  - docs/tasks/open/complete_projection_synchrony_enforcement_affordance.md
- Enables: materialized source-tree, DVCS-backed synchrony, semi-automatic
  ingestion

## Motivation

Design decisions operationalized:

- The declared complete projection (S^c), currently the source-tree projection
  (S_s), is a pure interpretation of the event log.
- Synchrony requires not only a logical frontier but a durable, inspectable
  artifact.
- Projection advancement without a concrete version carrier yields a "synced but
  empty" state that is semantically consistent but ergonomically insufficient.
- DVCS is the default mechanism for versioning complete projections, without
  elevating DVCS history to semantic authority.

A complete projection must therefore bind projection advancement to a concrete
version carrier.

## Goal

Ensure that advancing the declared complete source-tree projection produces a
materialized, versioned artifact backed by a DVCS working tree or bare
repository.

The projection frontier must correspond to an actual version of the source-tree,
not only to metadata stating that interpretation occurred.

## Design position (locked)

- DVCS is a version carrier, not a source of semantic authority.
- Events remain the canonical semantic record.
- A version of S_s corresponds to a DVCS revision produced by projection
  advancement.
- Projection advancement that claims success MUST leave behind a concrete,
  inspectable artifact.
- Frontier metadata alone is insufficient to represent a complete projection.
- Materialization must preserve node kind; Definitions carry payloads and must
  not be retyped as annotations.

## Deliverables

- Define the binding between source-tree projection advancement and a version
  carrier (DVCS working tree or bare repo).
- Ensure that advancing S_s:
  - materializes the projected tree into the carrier,
  - produces a new version identifier (e.g. commit or equivalent),
  - and records that identifier as part of the projection frontier.
- Bind carrier revisions to the base snapshot used for reconciliation so the
  carrier corresponds to a concrete surface state, not the full canonical graph.
- Support both:
  - working-tree-backed carriers (for interactive use),
  - and bare carriers (for non-interactive or headless workflows).
- Integrate with automatic complete projection advancement so materialization
  occurs on the happy path.

## Acceptance criteria

- After event-producing operations in the default workspace configuration:
  - the source-tree projection is materially present on disk,
  - and corresponds to a specific DVCS revision.
- tree (or equivalent) shows the projected source-tree content without requiring
  manual projection commands.
- The projection frontier records both:
  - the event frontier,
  - and the version-carrier revision.
- If materialization fails:
  - events remain recorded,
  - the projection is marked unsynchronized,
  - and no false "synced" state is reported.

## Non-goals

- DVCS commits are not events.
- DVCS history does not define semantic identity.
- No new user-facing DVCS workflows or commands.
- No requirement that a working tree exist in all configurations.

## Notes

This task introduces a concrete realization layer for complete projections,
allowing synchrony invariants to be observed materially rather than inferred
from metadata alone.
