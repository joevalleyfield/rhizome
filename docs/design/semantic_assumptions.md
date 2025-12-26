# Semantic Assumptions (A1–A5)

This document records the foundational semantic assumptions under which Rhizome
projection behavior is defined. These assumptions are axiomatic: they are not
policies, preferences, or options. Other design documents derive meaning and
constraints from them.

Unless explicitly scoped otherwise, these assumptions apply to the **source-tree
projection**.

Note: the synchrony invariant for complete projections (Sᶜ) is recorded in
`docs/design/workspace_synchrony_invariant.md`; it applies regardless of which
projection occupies the complete role.

---

## A1 — Global completeness

The source-tree projection (**Pₛ**) is **globally complete** with respect to the
semantic object graph (**O**) and its changes (**ΔO**).

For the intended domain of Rhizome semantics:

- Any object state in **O** can be rendered into **Sₛ**.
- Any semantic change **ΔO** can be expressed via a surface change **δₛ** and
  lifted back.

Any other projection that achieves the same completeness is equally
authoritative by construction. Authority is not exclusive.

---

## A2 — Stable object identity

Objects in **O** have **stable, projection-independent identities**.

In the source-tree surface:

- Identity is carried explicitly.
- Path, position, or shape are not identity-defining.

Other projections may lack the ability to surface identity explicitly and may
use heuristics when lifting. That limitation is projection-local and does not
weaken this assumption.

---

## A3 — Intent-default surface diffs (source-tree)

The source-tree surface is **intent-bearing**.

- Any observable difference between two valid source-tree states constitutes a
  surface-local change (**δₛ**).
- Normalization, formatting, and ordering belong to rendering (**Pₛ**), not to
  lift (**Pₛ′**).

There is no distinction between “incidental” and “intentional” diffs at the
source-tree level.

---

## A4 — Surface existence and lift

If a successor source-tree state **Sₛ′ exists** (i.e. parses into a minimally
well-formed surface), then:

- A surface transition occurred.
- **δₛ exists iff Sₛ ≠ Sₛ′**.
- Every **δₛ** is lifted by **Pₛ′** to some semantic change **ΔO**.

Semantic invalidity does not block lift. Invalid or inconsistent meaning is
represented in **O** (e.g. conflicts, invalid objects), not by suppressing
surface changes.

If the source-tree does not parse, **Sₛ′ does not exist** and no δₛ exists yet.

---

## A5 — Absence as semantic claim (source-tree)

In the source-tree surface, **absence is meaningful**.

When an object with a known stable identity is present in **Sₛ** and absent in
**Sₛ′**, that absence asserts a semantic claim.

- The corresponding **δₛ** is interpreted as deletion intent.
- The lifted result may be deletion, conflict, or another representation, but
  absence is never a no-op.

---

## Notes

- These assumptions collectively imply that omission in the source-tree is
  intentional and semantically significant.
- Projections that are partial, non-intent-bearing, or identity-ambiguous may
  explicitly relax or invert individual assumptions.
- Invariants and policies must be scoped against these assumptions to avoid
  overreach.
