# Conflicts (Concept)

This document defines conflicts as first-class semantic objects in Rhizome. It
clarifies how conflicts relate to identity, operations, events, and projections
without specifying resolution policy or new behavior.

---

## 1. Conflict Definition

A conflict is a durable semantic object that records incompatible outcomes from
operations. Conflicts are preserved as structure rather than treated as errors
or temporary states.

---

## 2. Identity and Provenance

- Conflicts have stable identity.
- Conflicts carry provenance that records which operations or events introduced
  the incompatible claims.
- Provenance is descriptive context; it does not resolve the conflict.

---

## 3. Conflicts as Conveyable Structure

- Conflicts are conveyable across projections like other semantic objects.
- A projection may omit a conflict, but omission does not imply non-existence.
- Conflict presence or absence reflects surface limits, not deletion.

---

## 4. Persistence Independent of Projection Shapes

- Conflicts persist independently of any single projection’s shape.
- Withdrawing a projection shape does not erase the conflict or its history.

---

## 5. Resolution as an Operation

- Resolving a conflict is an operation that produces new events and edges.
- Resolution does not retroactively remove the conflict’s existence or
  provenance.

This document does not specify resolution strategies or policy.

---

## 6. Non-Goals and Explicit Exclusions

- No resolution strategies or gating policy.
- No UI affordances or interaction flows.
- No new APIs, schemas, commands, or code changes.

---

## 7. Cross-Check Targets (A5/A6/A7)

This document clarifies the crosswalk items in `tmp/crosswalk_v2.md` by:

- defining conflicts as first-class objects with identity and provenance
  (A5.1/A5.2/A5.3),
- stating resolution as an operation without policy (A6.1/A6.2/A6.3),
- framing conflicts as durable residues of operations (A7.3).
