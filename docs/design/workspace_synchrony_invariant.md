# Workspace Synchrony Invariant (Complete Projections)

Status: locked invariant (design position; non-mechanical)

## Scope

This invariant applies to any workspace that declares at least one complete
projection (Sᶜ). It applies regardless of which projection occupies the complete
role (today: source-tree). Canonical serialization is an internal storage
strategy that may lag the complete projection; it is not a surface and does not
participate in Sᶜ authoring authority.

## Invariant

1. All semantic change enters the system as events.
   - There is no legitimate semantic mutation of the complete projection without
     corresponding event(s).
   - Surface-local changes (δ) are either liftable into events or refused; they
     do not exist independently.

2. The complete projection Sᶜ is always a pure interpretation of the event log.
   - At all times, Sᶜ == replay(E up to the declared frontier, under a declared
     interpreter).
   - There is no "dirty", "staged", or "ahead-of-events" complete projection
     state.

3. Synchrony is one-directional: events → complete projection.
   - The only meaningful synchrony operation is advancing Sᶜ by replaying new
     events.
   - Bidirectional reconciliation or snapshot-first workflows are explicitly
     disallowed.

3.1. Canonical serialization may lag Sᶜ.

- Serialization drift is permitted but must be bounded and observable.
- Drift repair/advancement must be affordable relative to replay.

1. The synchrony frontier is authoritative.
   - Synchrony is defined by a frontier mapping (event position + interpreter +
     projection).
   - The frontier advances only when events are successfully interpreted into
     Sᶜ.

2. Refusal is immediate and semantic.
   - If a proposed surface change cannot be expressed as events, it is refused
     and does not alter Sᶜ or the frontier.

## Rationale

These constraints are intentional and simplify determinism, auditability, and
projection synchrony.
