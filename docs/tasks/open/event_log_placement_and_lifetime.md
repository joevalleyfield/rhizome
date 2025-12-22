# Event Log Placement and Lifetime

- Category: ingestion / storage
- Purpose: define where event logs live and how long they persist
- Horizon: workspace data retention
- Outputs: event log placement rules and retention policy notes
- Success signal: event log location and lifecycle are explicit

## Goal

Clarify where event logs are stored, whether they are versioned, and how
retention/compaction should work as usage grows.

## Deliverables

- Documented event log location rules (current and target).
- Guidance on versioned vs ephemeral event logs.
- Notes on whether multiple logs are supported (per source/session).

## Exit Criteria

- Event log placement is explicitly documented.
- Retention/compaction expectations are stated.
- Behavior matches the current implementation baseline.

## Scope

- Event logs currently written to `project_root/events.jsonl`.
- Potential move to `.rhizome/events/` and related policy.

## Constraints / Invariants

- Must acknowledge the current placement in the project root.
- Do not assume multiple logs until specified.

## Anchors

- path: docs/ingest.md
- path: schema/ARCHITECTURE.md

## Dependencies / Enables

- depends_on: docs/tasks/open/workspace_init_and_root_semantics.md
- enables: docs/tasks/follow-on/event_log_compaction.md

## Lifecycle

- state: active
- progress: 2025-12-22 - task opened
