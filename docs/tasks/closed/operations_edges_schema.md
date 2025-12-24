# Operations and Edges Schema Concept Document

- Category: docs / schema
- Purpose: clarify operations → events → edges without changing behavior
- Horizon: schema-level concept clarification
- Outputs: `schema/operations_and_edges.md`
- Success signal: the operations/events/edges relationship is explicit

## Goal

Make explicit the relationship between operations, events, and edges, including
that edges are durable semantic consequences rather than authored actions.

## Scope

- temporal ordering of operations and events
- edge stability vs operation temporality
- conflicts as possible outcomes of operations (without policy)

## Explicit Non-Goals

- no schema changes
- no reducer redesign
- no lifecycle expansion
- no new APIs, commands, or code changes

## Cross-Checking Guidance

Target items in `tmp/crosswalk_v2.md`:

- Missing Surfaces: A2.1/A2.2/A2.3 (no explicit operation layer)
- Missing Surfaces: A7.1/A7.2 (operations-before-events and
  edges-as-consequences)
- Tension: A2.1/A2.6 (portability implied but not described)

## Intended Output

- `schema/operations_and_edges.md`

## Lifecycle

- state: closed
- progress: 2025-01-10 - task opened
- progress: 2025-01-10 - documented operations to events to edges relationship
