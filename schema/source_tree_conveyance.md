# Source-Tree Conveyance (Concept)

This document clarifies the structural specialness of the source-tree projection
without granting it epistemic authority. It explains conveyance without loss and
round-trip expectations in terms of existing behavior.

---

## 1. Source-Tree as a Conveyance Surface

The source-tree is a projection surface with conveyance guarantees. It is not a
source of semantic authority or interpretation.

- It is structurally special because it can represent information emitted by
  multiple projections within a single retained surface.
- It is not privileged for meaning; it is a persistence and conveyance surface.

---

## 2. Superset Representation

The source-tree is expected to be a superset projection in the following sense:

- For any projection P, properties representable in both P and the source-tree
  must remain representable after round-trip through the source-tree.
- The source-tree should be able to carry projection-derived structure without
  discarding it.

This is a conveyance guarantee, not an interpretation guarantee.

---

## 3. Conveyance Without Loss

“Convey without loss” means:

- properties representable in both projections remain intact,
- incompatibilities are preserved as structure rather than flattened or dropped,
- absence in one projection does not imply non-existence elsewhere.

Conveyance does not require a unified presentation; it only requires that
information can be retained and re-expressed.

---

## 4. Round-Trip Guarantees

Round-trip guarantees are expressed as a projection contract:

- P → source-tree → P' must not lose representable semantic information.
- P' may differ in presentation or ordering but must preserve identities and
  representable structure.

This aligns with existing projection round-trip expectations.

---

## 5. Interaction with Partial Projections

- Projections are partial by design.
- The source-tree can retain structures that are not present in a given
  projection, without implying those structures are invalid.
- A projection’s omission is not equivalent to deletion; it is a surface limit.

---

## 6. Non-Goals and Explicit Exclusions

- No “authoritative editing surface” claim.
- No persistence policy changes.
- No projection equivalence escalation beyond A1/A2.
- No new APIs, schemas, commands, or code changes.

---

## 7. Cross-Check Targets (A1/A3)

This document clarifies the crosswalk items in `tmp/crosswalk_v2.md` by:

- defining the source-tree as conveyance-only rather than authoritative (A1.2),
- introducing the superset conveyance framing (A3.1/A3.2/A3.3),
- stating that absence in one projection is not non-existence (A1.3).
