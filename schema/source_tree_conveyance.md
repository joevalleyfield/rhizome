# Source-Tree Conveyance (Concept)

This document clarifies the structural specialness of the source-tree projection
without granting it epistemic authority. It explains conveyance without loss and
round-trip expectations in terms of existing behavior.

---

## 1. Source-Tree as a Conveyance Surface

The source-tree is a universal carrier surface with conveyance guarantees. It is
not epistemically privileged over other globally complete projections for
interpretation. See `docs/design/source_tree_serialization_contract.md` for the
serialization limits and non-representability expectations that constrain this
surface.

- It is structurally special because it must represent information emitted by
  all projections within a single retained surface.
- It is not epistemically privileged for meaning; it is a persistence and
  conveyance surface.

Its authority derives from global completeness and intent-bearing diffs, not
from special status.

High intelligibility implies native accessibility: when a payload has a natural
form, the source-tree should materialize it in that form.

Explicitly forbidden: no node may exist only in a non-persistent projection.

---

## 2. Superset Representation

The source-tree is expected to be a superset projection in the following sense:

- For any projection P, properties representable in both P and the source-tree
  must remain representable after round-trip through the source-tree.
- The source-tree must be able to carry projection-derived structure without
  discarding it, as part of its universal representation role.
- Metadata must remain adjacent to payloads so native tools can consume
  materialized files without Rhizome-specific extraction.

This is a conveyance guarantee, not an interpretation guarantee.

---

## 3. Conveyance Without Loss

“Convey without loss” means:

- properties representable in both projections remain intact,
- incompatibilities are preserved as structure rather than flattened or dropped,
- absence in a partial projection does not imply non-existence elsewhere.

Conveyance does not require a unified presentation; it only requires that
information can be retained and re-expressed.

---

## 4. Round-Trip Guarantees

Round-trip guarantees are expressed as a projection contract:

- P → source-tree → P' must not lose representable semantic information for any
  node type that the source-tree can carry.
- P' may differ in presentation or ordering but must preserve identities and
  representable structure across the universal surface.

This aligns with existing projection round-trip expectations.

---

## 5. Interaction with Partial Projections

- Projections are partial by design.
- The source-tree can retain structures that are not present in a given
  projection, without implying those structures are invalid.
- A projection’s omission is not equivalent to deletion; it is a surface limit.

---

## 6. Non-Goals and Explicit Exclusions

- No “authoritative editing surface” claim beyond completeness and intent
  assumptions.
- No persistence policy changes.
- No projection equivalence escalation beyond A1/A2.
- No new APIs, schemas, commands, or code changes.
