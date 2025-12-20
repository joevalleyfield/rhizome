# Zero-Argument Log for Recent Events

- Category: Porcelain / Log
- Depends on: workspace_root_resolution_primitive.md
- Enables: (none)

## Goal

Add a default `rhizome log` view that shows the most recent events without
requiring subcommands, filters, or projections.

## Motivation

Rhizome can ingest events, but there is no low-friction way to inspect the
latest entries. A zero-argument log view lets operators verify what was just
recorded without learning additional CLI syntax.

## Deliverables

- New CLI surface: `rhizome log` (no subcommand).
- Default shows the most recent 10 events, ordered newest to oldest.
- Each entry renders:
  - event type
  - timestamp
  - short preview (first line or truncated text)
- Reads directly from `events.jsonl`; no projections or graph traversal.
- Refuses to act when no workspace root is present (jurisdiction gate).

## Constraints

- No filtering, grouping, paging, or advanced formatting.
- No new schema or projections.

## Acceptance

- Tests prove recent events appear after ingest.
- Running `rhizome log` outside a workspace root refuses with the existing gate.

## Outcome

- Added a zero-argument `rhizome log` view for recent events with timestamps,
  types, and short previews.
- Enforced workspace jurisdiction checks for log output.
- Added CLI tests covering recent output ordering and refusal outside a root.
