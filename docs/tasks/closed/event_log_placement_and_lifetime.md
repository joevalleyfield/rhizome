# Event Log Placement and Lifetime

- Category: ingestion / storage
- Purpose: define where event logs live and how long they persist
- Horizon: workspace data retention
- Outputs: event log placement rules and retention policy notes
- Success signal: event log location and lifecycle are explicit

## Goal

Make `.rhizome/` the canonical home for workspace event logs, document the
default placement, and state baseline retention expectations.

## Deliverables

- Documented event log location rules (default + explicit overrides).
- Guidance on versioned vs ephemeral event logs.
- Notes on whether multiple logs are supported (per source/session).

## Exit Criteria

- Event log placement is explicitly documented.
- Retention/compaction expectations are stated.
- Behavior matches the current implementation baseline.

## Scope

- Workspace default log path: `.rhizome/events/events.jsonl`.
- `--log` can target other locations but does not imply multi-log semantics.
- Legacy `project_root/events.jsonl` is a historical location; do not rely on
  it.

## Constraints / Invariants

- Log placement defaults to `.rhizome/events/events.jsonl` once a workspace root
  is present.
- Do not assume multiple logs until specified; explicit `--log` is still
  supported.

## Anchors

- path: docs/ingest.md
- path: schema/ARCHITECTURE.md

## Dependencies / Enables

- enables: docs/tasks/follow-on/event_log_compaction.md

## Lifecycle

- state: closed
- progress:
  - 2025-12-22 - task opened
  - 2025-12-22 - moved default event log to `.rhizome/events/events.jsonl` and
    documented baseline retention
  - 2025-12-22 - aligned tests with default log placement
  - 2025-12-22 - aligned source-tree feature coverage with default placement
