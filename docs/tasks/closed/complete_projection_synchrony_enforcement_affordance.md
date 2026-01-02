# Complete Projection Synchrony Enforcement Affordance

- Category: Projections / Synchrony
- Depends on: docs/tasks/open/workspace_projection_role_capability_affordance.md
- Enables: (none)

## Motivation

Design decision operationalized: "The complete projection S^c is always a pure
interpretation of the event log" and "Surface-local changes (delta) are either
liftable into events or refused."
(`docs/design/workspace_synchrony_invariant.md`)

The system must make it impossible for a complete projection to drift ahead of
or diverge from the event log.

## Goal

Enforce one-directional synchrony (events -> complete projection) and refuse
surface changes that cannot be expressed as events, while requiring any related
serialization drift to remain bounded, observable, and affordable to repair.

## Deliverables

- A synchrony check that verifies S^c is derived from the event log frontier
  before completing projection updates.
- A refusal path for surface-local edits that cannot be lifted into events.
- A frontier record (event position + interpreter + projection) used to gate
  advancing the complete projection.
- Synchrony checks operate against the projection's base snapshot (or refuse if
  missing), not against an unrelated canonical graph state.
- Synchrony mismatches refuse; no automatic repair.
- Serialization drift is explicitly bounded and observable, with a defined
  affordance for repair or advancement.

## Acceptance criteria

- No "dirty" or "staged" complete projection state exists after any operation.
- Projection advancement happens only via event replay.
- Refusals do not mutate S^c or the synchrony frontier.
- Serialization is not required to be current, but drift cannot be unbounded.

## Non-goals

- No bidirectional reconciliation or snapshot-first workflows.
- No changes to event schema or projection formats.

## Decisions (Locked)

- Synchrony frontier is projection metadata, not configuration.
- Synchrony frontier explicitly records base snapshot identity.
