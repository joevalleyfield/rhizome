# Porcelain → Reducer Invariants

This document defines the canonical relationship between **porcelain verbs**
(author-intent commands) and **reducer event semantics** (graph-level state
transitions). It closes the semantic gap between what porcelain promises, what
events encode, and what the reducer enforces. No porcelain verb may violate or
bypass these invariants.

## 1. Event Surface (Reducer Level)

Rhizome’s reducer accepts and enforces the following canonical event types:

### node_created

- Inserts a new node.
- Fails if the node ID already exists.

### node_updated

- Replaces an existing node (full overwrite).
- Fails if the node ID is missing.
- Used for edits, metadata changes, and renames (ID-stable cases).

### node_deleted

- Removes the node and all incident edges.
- No-ops if node absent.

### edge_created

- Adds an edge.
- Fails if:
  - edge ID already exists
  - source or target nodes do not exist
  - **semantic** edge introduces a cycle (checked via
    `_ensure_no_semantic_cycle`)

### edge_deleted

- Removes an edge if present.

### meta_attached / meta_detached

- Accepted but currently treated as graph-level no-ops.

### Ordering assumptions

- Nodes must exist before edges referencing them.
- Semantic edges are cycle-checked against existing semantic edges.
- Bundle acceptance emits canonical create/update/delete events only; no
  bundle-specific event type exists.

## 2. Porcelain Verbs (Intent Layer)

These verbs represent user intent and must produce events consistent with the
reducer invariants. Tools (mechanical helpers) are out of scope here.

- `bundle accept`
- `bundle export`
- `edit`
- `rename`
- `delete`
- `link`

## 3. Invariant Table (Authoritative)

| Verb          | Events Emitted                                                           | Enforces Reducer Invariants                         | Atomic  | Deterministic YAML | Notes                                                            |
| ------------- | ------------------------------------------------------------------------ | --------------------------------------------------- | ------- | ------------------ | ---------------------------------------------------------------- |
| bundle accept | node_created / node_updated / node_deleted / edge_created / edge_deleted | Yes — full preflight + DAG rules                    | **Yes** | **Yes**            | Only multi-node mutation path; rejects on any failure            |
| edit          | node_updated                                                             | Yes — target node must exist                        | Yes     | Yes                | Unified EDITOR + `--from-body`; updates `meta.modified`          |
| rename        | node_updated                                                             | Yes — target path must not collide; node must exist | Yes     | Yes                | ID stays stable; writes new file name; emits `prior_id`          |
| delete        | edge_deleted (incident) + node_deleted                                   | Yes — removes incident edges first                  | Yes     | N/A                | Refuses without `--force` when incident edges exist              |
| link          | edge_created                                                             | **Yes — DAG + duplicate checks**                    | Yes     | N/A                | Duplicate check on from/to/role; semantic DAG enforced preflight |
| bundle export | none                                                                     | N/A                                                 | N/A     | Yes                | Pure read → markdown                                             |

This table is normative: any porcelain behavior inconsistent with it is a bug.

## 4. Reducer-Level Invariants Porcelain Must Respect

Reducers enforce a consistent graph layer. Porcelain verbs must ensure that
emitted events satisfy:

1. Node existence constraints
   - `edge_created` requires both endpoints to exist.
   - `node_updated` and `node_deleted` require the node to exist.

1. Semantic DAG constraints
   - A semantic edge may not introduce a cycle.
   - `_ensure_no_semantic_cycle` is authoritative; porcelain runs DAG checks
     before emitting the event.

1. No duplicate edges
   - Edge IDs must be unique.
   - Porcelain enforces duplicate checks on semantic edges (from/to/role) before
     emission.

1. Deterministic mutation boundaries
   - Porcelain edits rewrite YAML deterministically.
   - Bundle acceptance materializes all nodes/edges deterministically.
   - Any failure aborts the entire porcelain action.

1. Atomicity
   - Only porcelain batches events (bundle accept).
   - Reducer assumes events arrive in isolation or in a coherent sublog.

## 5. Bundle Acceptance Semantics (Porcelain Obligations)

`bundle accept` is the canonical multi-node mutation mechanism. Porcelain
guarantees:

- All bundle mutations are validated before any event is emitted.
- Producer must:
  - create/update/delete nodes deterministically
  - insert edges only after corresponding nodes
  - enforce semantic DAG constraints
  - emit events in stable ordering
- On failure:
  - no YAML is written
  - no events are emitted
  - action aborts with diagnostics

## 6. Non-Goals

- Flow instantiation semantics
- Notebook-driven porcelain (v0.9)
- Annotation/auxiliary edge layers
- Speculative or partial mutations
- Proposal heuristics

## 7. Versioning

This document corresponds to **v0.7** of the roadmap (“Porcelain Contract
Hardening”). It remains valid until porcelain verbs or reducer event types
evolve.
