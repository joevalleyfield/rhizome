# Operations (Concept)

This document makes the implicit Operations model in Rhizome legible. It does
not introduce new behavior, APIs, schemas, or UI flows.

Operations are a semantic notion used to explain how identity, projections,
events, edges, and provenance already relate.

---

## 1. What an Operation Is (and Is Not)

### Definition

An operation is a semantic intent applied to one or more objects identified by
stable identity. It is independent of the projection surface used to express it.

### Non-definition

An operation is not:

- a projection surface,
- a UI interaction or command shape,
- an event schema, or
- a persistence policy.

---

## 2. Operations vs Events vs Edges

### Operations

- Operations are the semantic cause of change.
- Operations occur in time and are recorded as events.

### Events

- Events are the canonical record of operations.
- Events are the only durable mechanism that mutates graph state.
- Events capture provenance and projection metadata but do not grant authority
  to the emitting surface.

### Edges

- Edges are the durable semantic consequences of operations.
- Edges represent relationships resulting from applied events.

This separation is descriptive of existing behavior: reducers replay events and
produce graph state, including edges.

---

## 3. Operations and Projections (Expression, Not Authority)

Projections are expression surfaces for operations. They surface subsets of the
graph so operators can discover and express intent.

- Expressing an operation through a projection does not bind the operation’s
  meaning to that projection’s structure.
- A projection does not gain authority over an operation by being its surface of
  expression.
- Projection ergonomics may affect how an operation is expressed, but not its
  legitimacy.

This aligns with the crosswalk: projection-specific surfaces are the front door
for expression, while identity and events carry the authoritative semantics.

---

## 4. Identity and Provenance

Operations attach to identity, not to projection surfaces.

- Identity is derived from anchor tuples and shared across projections.
- Provenance records the projection context through which an operation was
  expressed.
- Provenance is descriptive context; it does not confer semantic authority.

In this model, identity anchors the operation, projections contextualize it, and
events record it.

---

## 5. Architectural Context

Rhizome is projection-driven and event-sourced. External artifacts are projected
into graph structure; mutations are recorded as events; reducers replay those
events into deterministic graph state.

Operations provide a semantic label for what is already happening:

- intent is expressed through projections,
- events record that intent in time, and
- edges encode the durable semantic outcomes.

---

## 6. Non-goals and Explicit Exclusions

- No new APIs, schemas, commands, or code changes.
- No redesign of selection, projections, reducers, or events.
- No UI or interaction flow definition.
- No conflict resolution policy specification.

---

## 7. Invariant Summary (A1/A2)

- Operations attach to object identity, not projection surfaces.
- Projections are expression surfaces for operations.
- Expressing an operation via a projection does not grant authority.
- Operations occur in time and are recorded as events.
- Edges represent durable semantic consequences of operations.
- Ergonomic differences across projections do not affect operational legitimacy.
