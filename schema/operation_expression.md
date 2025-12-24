# Operation Expression via Projections (Concept)

This document clarifies how operations are expressed through projections without
granting projections semantic authority. It does not introduce new behavior or
interfaces.

---

## 1. Expression Surfaces

- Projections are expression surfaces for operations.
- An operation may be discovered and expressed through a projection that only
  exposes a partial view of the underlying object.

---

## 2. Expression vs Authority

- Expressing an operation in a projection does not bind the operation’s meaning
  to that projection’s structure.
- Projections do not gain authority over operations by being the surface of
  expression.
- Authority resides in identity and event replay, not in the projection that
  surfaced the operation.

---

## 3. Partial Projections and Complete Operations

- Partial projections can express operations that affect properties they do not
  surface directly.
- The originating projection records provenance but does not constrain the
  semantic validity of the operation.

---

## 4. Portability in Principle

- Operations are attached to identity and therefore portable in principle across
  projections that can resolve that identity.
- Portability does not require identical interaction models or affordances.
- Differences in ergonomics do not affect operational legitimacy.

---

## 5. Provenance, Not Ownership

- Projection context is part of operation provenance.
- Provenance records how the operation was expressed, not who owns its meaning.

---

## 6. Non-Goals and Explicit Exclusions

- No projection redesign.
- No selection redesign.
- No UI parity requirements.
- No new APIs, schemas, commands, or code changes.

---

## 7. Cross-Check Targets (A2)

This document clarifies the crosswalk items in `tmp/crosswalk_v2.md` by:

- separating expression from authority (A2.1/A2.2/A2.3),
- describing portability in principle (A2.6),
- stating that ergonomics do not affect legitimacy (A2.4).
