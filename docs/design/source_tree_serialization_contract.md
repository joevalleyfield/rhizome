# Source-Tree Serialization Contract

Purpose: declare the serialization limits of the source-tree surface as a
constrained carrier of canonical graph state. This is a closure pass that
enumerates settled answers and records any remaining mechanical choices.

Status: active design position (non-normative; intended to guide alignment)

## 1. Role

Canonical serialization defines identity. The source-tree defines how much of
that identity a human can safely edit and carry through real workflows. The
source-tree is a constrained serialization with affordance guarantees; it never
redefines what the object is, nor acts as a semantic fallback.

The source-tree is the editing authority for the complete surface; canonical
serialization is internal storage that may lag and must not be treated as a peer
surface. Desync is allowed as long as drift is bounded and observable.

Accidental byte-for-byte alignment between source-tree materialization and
canonical serialization confers no authority and may disappear without notice.

## 2. Lossless Responsibilities (Settled)

The source-tree must serialize the following losslessly:

- Node identity (stable node IDs).
- Node kind (definition / instance / annotation).
- Explicit edges (typed relationships).
- Human-authored text payloads when represented natively by the source-tree (no
  reinterpretation).
- Metadata required to round-trip through projections without semantic
  invention.

This is an enumeration task per node kind, not a new theory. The source-tree is
a universal carrier, not a reducer.

## 3. Lossy-but-Declared Boundaries (Settled)

Loss is acceptable only when explicitly declared as loss. Implicit loss is
always a contract violation. The source-tree must not reinterpret or invent
structure to conceal loss.

Permitted loss always requires:

- an explicit declaration of non-coverage, and
- preservation of canonical authority for the omitted meaning.

Examples (conceptual, not prescriptive):

- Binary payloads remain raw files; no semantic reinterpretation.
- Unsupported node kinds surface as non-representable, not tunneled.
- Partial projections remain partial and declared as such.

## 4. Non-Representability (Open: Form Only)

Non-representability must be explicit and must refuse semantic tunneling.
Non-representability is a first-class outcome, not an error condition.
Annotations are never payload carriers.

The remaining open choice is mechanical form, not semantic rule:

- Sentinel file vs sentinel node vs projection-level diagnostic.
- Location: alongside nodes vs a projection diagnostics registry.

The contract can require explicit refusal without fixing the representation yet.

## 5. No Semantic Tunneling (Settled)

The source-tree must not smuggle semantics through:

- filenames,
- directory structure alone, or
- annotation bodies.

If something is semantic, it must have a node kind and/or edge in the graph.

## 6. Authority Boundary (Settled)

- Canonical identity lives in canonical serialization bytes and event-derived
  snapshots.
- Source-tree materialization is an affordance layer; it can serialize canonical
  state but never defines identity.
- Colocation of canonical bytes inside a workspace does not confer filesystem
  authority.

## 7. Documentation Follow-Through

- Enumerate lossless fields per node kind in source-tree docs.
- Centralize the no-tunneling prohibitions in source-tree and architecture docs.
- Add a clear statement that source-tree/canonical byte alignment is accidental.
