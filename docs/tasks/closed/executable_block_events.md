# Executable Block Events Policy

- Category: Schema / Events
- Depends on: (none)
- Enables: schema/events/execution.md

## Goal

Define the schema-level policy that makes executable blocks first-class,
provenance-tracked canonical events, independent of any document format.

## Deliverables

- Policy definitions for ExecutableBlock, ExecutionRequested,
  ExecutionCompleted, and artifact types.
- Explicit invariants for execution boundaries, provenance requirements, and
  apply/acceptance separation.
- Lifecycle description that covers request -> completion -> optional
  acceptance.
- Non-goals noted (no UI, no implementation, no task orchestration, no perf).

## Notes

- Execution never mutates canonical state by itself; mutations require explicit
  apply/acceptance events.
- Outputs are canonical artifacts; inline display is projection-only.
