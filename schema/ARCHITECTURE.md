# Rhizome Architecture

## 1. System Overview

```text
Human / Agent
   ↓
Input Modality (prompt • gesture • voice)
   ↓
Local Model / Parser Layer
   ↓
Interaction Primitives API
   ↓
Reasoning Bus (event stream)
   ↓
Backbone Graph (definitions • instances • annotations)
   ↓
Storage / Policy Layer
```

**Flow:**  
Modality → structured primitive → event → replay → graph → persisted
snapshot/log.

The system behaves like a merge of a notebook, a semantic graph, and a DVCS:  
free-form interaction, strict reduction, deterministic state.

## 2. Core Layers

### 2.1 Input Modalities

Collection endpoints for human or programmatic intent. They produce unstructured
input only—no semantics yet.

### 2.2 Local Model / Parser

A lightweight front-end interpreter:

- grounding and intent classification
- entity reference resolution
- optional micro-summarization (context smoothing)
- early error detection
- converts user input → **interaction primitives**

It does _not_ mutate graph state directly.

### 2.3 Interaction Primitives

The canonical verbs Rhizome understands:

`create • update • link • annotate • promote • ablate • compose • apply`

Each primitive expands into one or more **events**. This is the strict API
boundary for all modification.

### 2.4 Reasoning Bus

The append-only event log:

- ordered
- validated
- hash-chained
- replayable
- subscribable

Functions:

- `append(event)`
- `subscribe(filter)`
- `replay(range or full)`

The bus feeds reducers that build graph state.

### 2.5 Backbone Graph

The authoritative state derived from event replay.

Rhizome defines three first-class entities:

- **Definition Node** – canonical unit of knowledge (conceptual, structural,
  executable)
- **Instance Node** – particular application of a definition (call-site,
  composition, structural use)
- **Annotation Node** – commentary, metadata, layout, or narrative

Graph edges are **typed**:

- `semantic` — forms a DAG
- `annotation` — can be cyclic
- `layout` — UI/view-only, can be cyclic
- `meta` — provenance edges, optional cycles

**Semantic DAG constraint:**  
The semantic subgraph must remain acyclic. Other layers may cycle freely.

**Canonical Node Format:**  
Each node is a standalone file (YAML/JSON), deterministic in structure and
serialization.  
`body.content` is free-form Markdown/code; semantics live outside it.

Reducers operate only over explicit structure, not heuristics.

### 2.6 Storage / Policy Layer

Backend abstraction for:

- event log
- canonical node files
- graph snapshots
- metadata caches

Policy profiles govern:

- visibility / scoping
- signature and integrity mode
- destructive-edit behavior (ablation)
- retention / pruning
- encryption and redaction

Policy changes **do not** alter core semantics—only surface behavior.

---

## 3. Supporting Components

| Component                          | Role                                                                                                  |
| ---------------------------------- | ----------------------------------------------------------------------------------------------------- |
| **Schema Registry**                | Versioned specs for nodes, edges, events, bundles                                                     |
| **Validator**                      | Validates events and node files against schema + DAG                                                  |
| **Viewer**                         | Graph UI with semantic, annotation, layout modes                                                      |
| **Prompt Console**                 | Text interface bound to primitives                                                                    |
| **Snapshot Tool**                  | Full-state snapshots for fast reload and diff                                                         |
| **Porcelain → Reducer Invariants** | Alignment of porcelain verbs with reducer/event invariants (`schema/porcelain_reducer_invariants.md`) |
| **Heuristics Layer**               | Importers (Pandoc, AST, etc.) that suggest structure                                                  |

Heuristics never write directly to the graph—they produce suggestions.

---

## 4. Data Flow Summary

1. User acts via modality.
2. Parser translates → primitive.
3. Primitive emits event(s).
4. Reasoning Bus appends and validates.
5. Reducers replay → update Backbone Graph.
6. Viewer reflects updated state.
7. Storage persists event log + snapshots.

Determinism is anchored by event order and canonical node files.

---

## 5. Extensibility Principles

- **Deterministic core:** event replay yields identical graph on all backends.
- **Typed layers:** semantic DAG + free-form annotation/layout graphs.
- **Heuristic optionality:** importers may propose structure, never enforce it.
- **Policy-driven:** behavior adapted through config, not forks.
- **Ablation-aware:** destructive edits explicit and reversible.
- **Compositional semantics:** structural operators define graph rewiring, not
  runtime code.

---

## 6. Next Steps

1. Finalize Schema v0 for `Node`, `Edge`, `Event`.
2. Implement minimal parser/validator for canonical node files.
3. Build event bus + reducer loop.
4. CLI (`append`, `replay`, `inspect`) and snapshotting.
5. Light viewer prototype + prompt console.
6. Begin definition/instance editing workflows.

### ID Stability + Projection Anchors (v0.4+)

- Projection identity derives from anchor tuples (`origin`, `path`, `anchor`) as
  defined in `schema/projection.md`.
- Definitions/instances/annotations should use deterministic UUIDs seeded by
  those anchors; names/titles do not change IDs.
- Projection hints travel in `meta.projection_hints` (nodes) and
  `metadata.projection` (events) to make reprojection reversible.
- Ordering uses `meta.order.position` / `key` instead of traversal order.
- Helpers: see `src/rhizome/ids.py` and `src/rhizome/projection/identity.py`.

---

## 7. Cross-Layer Diagram

```mermaid
flowchart LR
  A[Markdown / Flow Spec / Nodes] --> B[Bundle Parsing<br/>Flow Build]
  B -->|accept| B2[Bundle Acceptance<br/>Validation]
  B2 -->|events| C[Append-Only Event Log]
  C -->|replay| D[Reducer<br/>BackboneGraph]
  D -->|materialize| E[Snapshot JSON]
  D -->|render| F[Views: Text / DOT]
  E -->|feed| F
```

Rendered SVG (static) lives at `schema/ARCHITECTURE.svg` for quick viewing
without Mermaid tooling. Regenerate with:

```bash
npm run render:architecture  # extracts mermaid from this doc and runs mmdc
```
