# Automatic Complete Projection Advancement

- Category: Projections / Synchrony
- Depends on:
  docs/tasks/open/complete_projection_synchrony_enforcement_affordance.md
- Enables: semi-automatic ingestion, continuous workspace synchrony

## Motivation

Design decisions operationalized:

- The declared complete projection (S^c) is a pure interpretation of the event
  log.
- All semantic intent is recorded as events; projections are recoverable views.
- Manual projection is an escape hatch, not part of the happy path.
- Event durability takes precedence over projection completeness.

Event-producing operations must therefore attempt to advance the declared
complete projection automatically, without blocking event recording on surface
failures.

## Goal

Ensure that, in the default workspace configuration, the declared complete
projection is kept synchronized with the event log automatically, while
preserving the primacy and durability of events.

Projection desynchronization is treated as an explicit, detectable degraded
state-not as a veto on recording intent.

## Design position (locked)

- Event append MUST succeed independently of projection advancement success.
- Auto-advancement MUST be attempted immediately after event append.
- Failure to advance the complete projection:
  - MUST NOT roll back or prevent event recording.
  - MUST result in the complete projection being marked unsynchronized.
  - MUST reduce the projection's effective authority (treated as incomplete)
    until repaired.
- Silent desynchronization is forbidden.

## Deliverables

- A post-append hook that:
  - runs after any successful event append,
  - attempts to advance the declared complete projection when a workspace exists
    and a complete projection is declared.
- Detection and marking of projection desynchronization when advancement fails.
- Capability gating such that an unsynchronized complete projection behaves as
  incomplete until repaired.
- Wiring into all default event-producing operations (conversation import,
  annotation, edit, recompute, etc.), without requiring explicit projection CLI
  invocation.

## Acceptance criteria

- Event-producing commands always record events in the default path.
- Auto-advancement of the declared complete projection is attempted after each
  event append.
- If auto-advancement succeeds:
  - the projection frontier matches the event frontier.
- If auto-advancement fails:
  - the failure is explicitly surfaced or detectable,
  - the projection is marked unsynchronized,
  - projection-derived write capabilities are refused,
  - event recording remains unaffected.
- It is impossible for events to be appended silently while leaving S^c both
  stale and undetected.

## Non-goals

- No transactional coupling between event append and projection advancement.
- No new CLI commands or flags to trigger auto-advancement.
- No changes to projection semantics, lift rules, or boundary enforcement.
- No introduction of explicit "scar events" at this stage.

## Notes

Manual projection remains available as a diagnostic or repair mechanism. Future
work may introduce explicit scar artifacts if experience shows the implicit
desynchronization state to be insufficient.
