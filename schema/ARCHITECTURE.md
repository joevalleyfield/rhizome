# Rhizome Architecture

This document defines the canonical architectural layers of Rhizome as a
deterministic, projection-driven, event-sourced semantic graph engine.

It describes what is authoritative, how external artifacts enter canonical
state, how events are produced and consumed, and how the Backbone Graph is
maintained.

Purpose: define schema-level architectural layers and canonicalization
boundaries. This document focuses on how external artifacts become events and
how the reducer maintains authoritative state.

---

## 1. System Overview

```text
Human / Agent
   ↓
Input Modality (prompt • gesture • programmatic)
   ↓
Local Model / Parser (suggestions only)
   ↓
Intake Pipelines (canonicalization)
   ↓
Event Log (append-only, validated, hash-chained)
   ↓
Reducer (deterministic fold)
   ↓
Backbone Graph (definitions • instances • annotations)
   ↓
Storage / Policy Layer
```

**Flow:**  
Intent → heuristic suggestion → **intake pipeline** → event → replay → graph →
snapshot/log.

Rhizome merges three properties:

- **Notebook-like malleability** (free-form input)
- **DVCS-like durability** (append-only log + replay)
- **Graph-system clarity** (definitions, instances, annotations)

Determinism anchors the entire system.

---

## 2. Core Layers

### 2.1 Input Modalities

Entry points for human or programmatic interaction:

- prompt text
- structured requests
- file edits
- notebook executions
- browser-based transcripts

Modalities produce **unstructured or semi-structured input only**.  
They never modify canonical state.

---

### 2.2 Intake Pipelines (Canonicalization)

Intake pipelines convert _external artifacts_ into **canonical Rhizome events**
or **structural bundles**. Render projections are downstream views and do not
produce canonical events.

They define:

- **identity** via `anchor_uuid(surface, path, order)`
- **required metadata** (`projection_type`, `projection_source`,
  `projection_order`, `projection_id`)
- **deterministic ordering**
- **structural or event shapes** for each surface
- **reducer-safe semantics**

Intake pipeline rules are fully specified in `schema/*-projection.md`. Chunk-
producing pipelines MUST attach reasons per `schema/chunk_reason.md` (symbols
first, folding optional, heuristics otherwise) so segmentation stays auditable;
see fixtures under `tests/data/chunks/`.

Projection authority is scoped by workspace jurisdiction: canonical projections
operate only within a workspace root boundary, and external material requires
explicit import with provenance. See `schema/workspace-root.md`.

Authoritative intake pipelines:

| Surface      | Schema Document                     | Modes               |
| ------------ | ----------------------------------- | ------------------- |
| source-tree  | `schema/source-tree-projection.md`  | structural          |
| Notebook     | `schema/notebook-projection.md`     | events / structural |
| Conversation | `schema/conversation-projection.md` | events / structural |

All pipelines share the **universal projection identity** and use the **shared
projection-metadata validator**.

Intake pipelines sit **between** parsing heuristics and the event log.  
They are the _only_ producers of canonical state derived from external
artifacts. Render projections are downstream views only.

---

### 2.3 Local Model / Parser (Advisory Only)

A lightweight interpreter for input smoothing:

- grounding and entity reference suggestions
- summarization and error signaling
- candidate structural inferences (Pandoc, AST, etc.)
- tokenization for projection preparation

This layer **never** mutates graph state and **cannot** emit canonical
structure.

It may propose structure, but only **projection surfaces** decide what becomes
authoritative.

---

### 2.4 Interaction Primitives

The verb-level API for intentional modifications:

`create • update • link • annotate • promote • ablate • compose • apply`

Each primitive expands into one or more **events**.  
All modifying actions flow through this boundary.

Primitives may be initiated:

- directly (CLI, porcelain)
- indirectly (projection surfaces)

All primitives must preserve reducer invariants.

---

### 2.5 Reasoning Bus (Event Log)

The append-only, hash-chained event stream:

- strict ordering
- canonical serialization
- hash-link integrity
- replayable and subscribable
- invariant-checked on append

Functions:

- `append(event)`
- `replay(range|full)`
- `subscribe(filter)`

The event log is the _single source of truth_ for all semantic changes.

---

### 2.6 Reducer

A deterministic fold of the event log into graph state.

Reducer responsibilities:

- apply node/edge lifecycle events
- enforce **semantic DAG constraint**
- enforce projection metadata correctness
- reject malformed or contradictory events
- maintain stable node/edge maps
- prohibit side-channel mutations

Reducers operate only on **explicit** event data, never heuristics.

---

### 2.7 Backbone Graph

The authoritative semantic state produced by reducer replay.

Three first-class node kinds:

- **Definition Node** – canonical unit of knowledge and the sole payload carrier
- **Instance Node** – non-authoritative realizations that do not carry payload
- **Annotation Node** – non-authoritative metadata (commentary, provenance,
  layout hints)

Edge kinds:

- `semantic` — forms a strict DAG
- `annotation` — cycles permitted
- `layout` — view-only, arbitrary shape
- `meta` — provenance edges, cycles permitted

Nodes are persisted as **canonical YAML files**, deterministically serialized,
as a storage serialization of canonical graph state. These files may be partial,
compacted, regenerated, or lazily updated, and they are not the source-tree
surface, even if colocated in a workspace. `body.content` is free-form;
semantics are represented structurally.

Backbone Graph state is **purely derived** via reducer replay.

---

### 2.8 Storage / Policy Layer

Backend abstraction for:

- event logs
- canonical node files (storage serialization, not filesystem authority)
- snapshots
- metadata indices and caches

Policy governs:

- visibility / scoping
- integrity and signature modes
- ablation and destructive-edit semantics
- retention / pruning
- encryption / redaction

Policies modify _behavior_, not meaning.

---

## 3. Supporting Components

| Component             | Role                                                                             |
| --------------------- | -------------------------------------------------------------------------------- |
| **Schema Registry**   | Versioned specs for nodes, edges, events, bundles, projection surfaces           |
| **Validator**         | Enforces schema correctness + semantic DAG invariants                            |
| **Viewer**            | Deterministic text/DOT/JSON renderers for graphs/events/bundles                  |
| **Snapshot Tool**     | Captures full-state JSON snapshots for fast loading and diffing                  |
| **Porcelain Layer**   | Stable CLI for user-facing operations; aligned with reducer invariants           |
| **Heuristics Layer**  | Pandoc/AST/etc. hinting systems; advisory-only, never authoritative              |
| **Bundle Acceptance** | Enforces structural correctness and projection metadata for bundle-based imports |
| **Chunk Reasons**     | Chunk-producing projections must attach reasons per `schema/chunk_reason.md`     |

Heuristics produce **suggestions**; projection surfaces and reducers enforce
**truth**.

---

## 4. Data Flow Summary

```text
Input → Parser/Heuristics → Projection Surface → Event Log → Reducer → Backbone Graph → Snapshot/View
```

1. Intent arrives via modality.
2. Parser prepares hints.
3. **Projection Surface** determines canonical IDs, metadata, ordering, and
   event/structure.
4. Event Log appends, validates, and chains.
5. Reducer folds → Backbone Graph.
6. Viewer and porcelain reflect state.
7. Storage maintains logs, snapshots, and canonical node files.

Determinism is anchored by:

- projection identity
- event order
- canonical YAML node formats
- invariant-preserving reducer semantics

---

## 5. Extensibility Principles

- **Deterministic core:** replay always converges to identical state.
- **Typed layers:** semantic DAG + flexible annotation/layout/meta layers.
- **Surface modularity:** new projections must define their schemas in
  `schema/`.
- **Heuristic optionality:** importers propose; projections decide; reducers
  enforce.
- **Policy-driven:** operational differences determined by config, not
  semantics.
- **Ablation-aware:** destructive edits explicit and reversible by design.
- **Compositional semantics:** structural operators define graph rewiring, not
  runtime execution.

---

## 6. Projection Identity & Deterministic Surfaces

Rhizome’s projection layer is the canonical boundary for all external artifacts.

Projection identity derives from anchor tuples:

```text
(origin, path, order) → projection_id
```

Every projection must emit:

- stable UUIDs
- full projection metadata
- deterministic ordering
- reducer-safe events or structural bundles

Projection metadata is preserved end-to-end across:

- event logs
- reducer replay
- snapshot rendering
- porcelain operations

### Snapshot/Epoch Identity (Additive to Node IDs)

- Node IDs remain opaque UUIDs (v4/v5) and do not encode semantics; they behave
  like JJ change-ids (low churn, storage-independent).
- Snapshot/Epoch IDs are content-addressed hashes derived from canonical bytes
  (`rh.canon.v1` in `schema/canonical_snapshot_serialization.md`); they exclude
  incidental/storage fields and enforce deterministic ordering/encoding.
- Snapshot/Epoch metadata is additive: existing node IDs and projection fixtures
  remain valid.
- History thinning uses rewrite manifests mapping
  `old_snapshot_id → new_snapshot_id` with a resolver that supports multi-hop
  chains; provenance lookups must apply the resolver before dereferencing stored
  snapshots.

---

## 7. Cross-Layer Diagram

```mermaid
flowchart LR
  A[External Artifact<br/>(notebook • file • transcript)] --> B[Projection Surface<br/>(identity + structure)]
  B -->|events| C[Append-Only Event Log<br/>(hash-chained)]
  C -->|replay| D[Reducer<br/>(BackboneGraph)]
  D -->|materialize| E[Snapshot JSON]
  D -->|render| F[Views: Text / DOT / JSON]
  E -->|feed| F
```

A static rendering is available at `schema/ARCHITECTURE.svg`.  
Regenerate using:

```bash
npm run render:architecture
```
