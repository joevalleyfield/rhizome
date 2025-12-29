# Source-Tree Serialization Contract

- Category: projections / serialization
- Outcome: explicit serialization limits for source-tree as a constrained
  carrier of canonical graph state
- In scope: source-tree projection docs, canonical serialization docs,
  architecture docs
- Out of scope: new node kinds, new projections, schema versioning, storage
  backends
- Success signal: the source-tree contract states what must be lossless, what
  may be lossy-but-declared, and how non-representability is surfaced

## Goal

Define the serialization limits of the source-tree surface as a constrained
serialization of canonical graph state. This clarifies the overlap with
canonical serialization without pretending the layers are orthogonal.

## Context

Source-tree is both:

- a universal carrier surface (human-affordant, editable), and
- a serialization of canonical graph state (projection-derived).

Canonical serialization defines byte-level identity for the graph. The
source-tree must not redefine identity, but it does serialize canonical state
with additional affordance constraints.

## Open questions

- What portions of canonical graph state must the source-tree serialize
  losslessly (byte- or value-exact)?
- What portions may be lossy but must be explicitly declared as such?
- What is the required representation for non-representability (explicit
  refusal, sentinel files, structured diagnostics), and where does it live?
- What guarantees prohibit semantic tunneling via filenames, directory
  structure, or annotation bodies?
- How should the contract describe cases where source-tree and canonical
  serialization happen to align byte-for-byte (accidental vs guaranteed)?

## Deliverables

- A short “Source-Tree Serialization Contract” section defining:
  - lossless vs lossy-but-declared boundaries,
  - explicit non-representability handling,
  - and prohibitions on semantic tunneling.
- References and terminology alignment with:
  - `schema/source-tree-projection.md`
  - `schema/source_tree_conveyance.md`
  - `schema/canonical_snapshot_serialization.md`
  - `docs/design/architecture.md`

## Notes

This task re-scopes earlier “disambiguation” work: source-tree is a constrained
serialization with affordance guarantees, not an orthogonal layer.
