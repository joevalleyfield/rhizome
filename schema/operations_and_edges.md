# Operations and Edges (Concept)

This document clarifies the existing relationship between operations, events,
and edges. It does not introduce new behavior, schemas, or policy. See
`schema/operation.md` for the operations concept baseline.

---

## 1. Relationship Summary

- Operations are semantic intent applied to object identity.
- Events are the canonical record of operations in time.
- Edges are the durable semantic consequences of operations after replay.

---

## 2. Operations and Time

- Operations occur in time and are recorded as events.
- Event order is the authoritative sequence for reducer replay.
- The temporal ordering of operations is expressed through event ordering, not
  through edges.

---

## 3. Events as Records, Not Authority

- Events capture operations without granting authority to the projection surface
  that expressed them.
- Events are the only mechanism that mutates graph state, but they do not encode
  operational meaning beyond their explicit payloads and metadata.

---

## 4. Edges as Durable Consequences

- Edges are the durable semantic relationships produced by applying events.
- Edges are not authored actions; they are outcomes of operations after replay.
- Edge stability reflects identity and projection invariants, not the transient
  act of expression.

---

## 5. Conflicts as Possible Outcomes

- Operations may yield incompatible outcomes.
- Conflicts are treated as durable structure when they exist, but this document
  does not specify conflict policy or resolution.

---

## 6. Non-Goals and Explicit Exclusions

- No new APIs, schemas, commands, or code changes.
- No reducer redesign or lifecycle expansion.
- No policy for conflict resolution or gating.
- No UI or interaction model definition.

---

## 7. Cross-Check Targets (A2)

This document exists to clarify the A2 relationships in `tmp/crosswalk_v2.md`,
especially:

- operations recorded as events (A2.1/A2.5),
- edges as durable consequences (A7.2),
- operation temporality vs edge stability (A7.1/A7.2).
