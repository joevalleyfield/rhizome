# Response Outline Projection

- Category: Projection / View
- Depends on: response_decomposition_projection.md
- Enables: (none)

## Goal

Provide a minimal, human-oriented outline projection that groups and prioritizes
response parts for navigation without creating new events or persistence.

## Motivation

Response split output can be verbose. An outline projection should surface the
most actionable elements (sections, examples, and code blocks) while collapsing
prose into a compact summary.

## Deliverables

- New CLI surface:
  - `rhizome projection response-outline --last`
- Behavior:
  - Consumes the response resolved by `rhizome conversation last`.
  - Groups response parts by section headers.
  - Collapses consecutive prose into a single outline line.
  - Highlights section titles, code blocks, and usage examples.
- Refuses to act when no workspace root is present (jurisdiction gate).

## Constraints

- Read-only derivation; no persistence beyond projection cache.
- No new schema or event types.
- No semantic interpretation beyond lightweight grouping heuristics.

## Acceptance

- Tests demonstrate stable grouping and highlighting from a known response
  fixture.
- Running the command outside a workspace root refuses with the existing gate.
