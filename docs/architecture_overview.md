# Rhizome Architecture Overview (Projection-Era Edition)

## Purpose

Rhizome has evolved into a deterministic, projection-driven, event-sourced
semantic graph system. This document orients new engineers to the architecture
as it stands **after** the reprioritization of identity, projection surfaces,
and reducer safety rails.

Purpose: provide onboarding context and rationale for the current architecture.
This is explanatory, not normative; canonical invariants live in
`docs/design/architecture.md` and `schema/ARCHITECTURE.md`.

It explains:

- what problem Rhizome solves,
- why the architecture is structured the way it is,
- how external artifacts become canonical state,
- how the event log and reducer maintain determinism,
- how annotations, projections, and execution domains fit together,
- and where a newcomer should begin exploring the codebase.

The emphasis is clarity: **what is authoritative** and **what is advisory** in
the system.

---

## Forward Vision

“Forward” means reducing the distance between Rhizome today and the unified
knowledge medium described in `vision.md`. Concretely:

- **Integration depth increases** across conversation, narrative, tasks, code,
  events, graph, and projections so that every surface understands the same core
  structure.
- **Bundle and sublog operators** become first-class citizens so provenance and
  replay abstractions flow through reducers, projections, and event-driven
  tools.
- **Surfaces become interchangeable:** updates on one projection transit through
  the reducer stack and produce coherent updates across identity anchors,
  lineage invariants, and downstream views.
- **Semantic continuity strengthens:** identity, lineage, and reducer invariants
  become richer and more reliable, providing deterministic hooks for TUI/viewer
  diagnostics.
- **Cognitive friction decreases:** navigation fits human thought patterns —
  recursive, exploratory, nonlinear — with the TUI serving as the debugging
  substrate that keeps projections light and tethered to the event log.
- **Expressiveness increases:** Rhizome captures intentions, reasoning, and
  transformations beyond what any single surface can express alone.

This “Forward” articulation touches projections, bundle/sublog operators, the
reducer stack, identity/lineage invariants, provenance/event log semantics, and
the TUI that surfaces them.

---

## 1. Core Insight

Rhizome represents three fundamental ideas:

1. **Every external artifact must be projected**  
   — files, notebooks, transcripts, markdown, tool outputs  
   — all become canonical structure through explicit projection rules.

2. **Every mutation is an event**  
   — events carry stable identity, provenance, projection metadata, and semantic
   intent; the reducer is the only mechanism that mutates graph state.

3. **All structure is deterministic and replayable**  
   — given the same projections and the same event log, every reducer replay
   yields the same Backbone Graph.

This reduces the system to a small set of principles:

- structure is produced by **projection**,
- meaning is carried by **events**,
- truth is defined by **replay**,
- context is **projection-derived**,
- and identity derives from **projection anchors**.

Everything in Rhizome flows from these.

---

## 2. Why the Architecture Changed

Early prototypes assumed notebooks were the primary source of structure.  
Real-world usage showed:

- structure comes from many sources (Markdown, notebooks, files, transcripts),
- tools outside Rhizome need to generate events,
- stable identity must be assigned _before_ events are produced,
- annotations must be the extensibility layer (avoiding node-type explosion),
- and deterministic reprojection requires strong metadata and invariant checks.

This forced an inversion:

**Intake pipelines became the front door of the system**,  
not the parser or notebook semantics.

Identity stability and projection metadata now form the foundation under all
higher layers.

As a result, Rhizome is:

- **projection-centric**,
- **event-rich**,
- and capable of hosting multiple execution domains coherently.

---

## 3. Architectural Stack (Current Model)

Rhizome now uses the following conceptual layers:

### **Layer 0 — Core Schemas (Node, Edge, Event)**

These define:

- definition / instance / annotation nodes
- semantic / annotation / layout / meta edges
- event envelopes, types, and payload rules
- graph invariants, including the semantic DAG constraint

Minimal by design. Everything else builds on them.

---

### **Layer 1 — Annotations (Extensibility Layer)**

Annotations provide:

- extra structure,
- ordering hints,
- tool-specific metadata,
- provenance,
- narrative,
- UI layout hints,
- and durable attachment to nodes or events.

They are the universal mechanism for extending the graph without modifying
definition/instance semantics.

Annotations are non-authoritative metadata and do not carry primary payload.

---

### **Layer 2 — Event Metadata**

Every event carries:

- projection identity fields,
- provenance information,
- execution domain,
- optional semantic intent,
- and arbitrary extension metadata.

This metadata allows the reducer to fold events into the Backbone Graph
deterministically.

---

### **Layer 3 — Intake Pipelines (Canonicalization)**

Intake pipelines are the universal transformation mechanism for external
artifacts:

- source-tree → structural nodes + section edges
- Notebook → cell events or annotation nodes + next edges
- Conversation/Transcript → message events or annotation nodes
- Markdown → outline trees and link edges
- Tool Outputs → events and annotations

Intake pipelines:

- assign **stable UUIDs**,
- attach required **projection metadata**,
- define **ordering**,
- enforce **deterministic structure**,
- and guarantee **replay safety**.

This is now the **front door** of Rhizome.

Render projections are downstream views that do not emit canonical events.

---

### **Layer 4 — Execution Domains (Federated Runtimes)**

Execution domains (e.g., Python kernel, shell command, renderer) are not special
cases. Each one:

- consumes projected structure,
- produces events that reference projection metadata,
- and extends the Backbone Graph via the same reducer pipeline.

Multiple execution domains can operate in parallel as long as they emit reducer-
safe events.

---

### **Layer 5 — Event Layer (v1)**

The unified event layer provides:

- event type definitions,
- stable payload schemas,
- canonical JSON serialization (identity bytes, not filesystem authority),
- ordered, hash-chained append operations,
- replay semantics,
- and a consistent meaning model for mutations.

Events are the **only** way to modify canonical state.

---

### **Layer 6 — Reducer**

The reducer:

- folds events in order,
- enforces invariants (semantic DAG, projection correctness, metadata
  integrity),
- updates the Backbone Graph,
- rejects malformed or contradictory events,
- and guarantees deterministic convergence.

Reducers are intentionally stateless and replayable.

---

### **Layer 7 — Backbone Graph**

Authoritative semantic state, consisting of:

- definition nodes,
- instance nodes,
- annotation nodes,
- typed edges,
- stable IDs,
- and deterministic serialization (a storage strategy, not an editing surface).

Canonical state lives here, while serialization may be partial or lagging
without changing authority.

---

### **Layer 8 — Viewer Surfaces**

Text, DOT, and JSON viewers expose:

- node/edge structure,
- projections,
- annotations,
- event metadata,
- semantic/annotation/layout distinctions,
- deterministic ordering.

Snapshot views produce a hashable, stable representation.

---

### **Layer 9 — Notebook Semantics (Downstream Only)**

Notebook behavior (cell identity, execution, ordering, outputs) now emerges
from:

- the notebook projection rules,
- the event schema,
- and the reducer’s invariants.

Notebook logic is no longer embedded upstream of the architecture.

It is simply “another projection + another execution domain.”

---

## 4. How This Maps to the Roadmap

The roadmap phases directly correspond to the architectural stack:

1. Annotation contract
2. Event metadata contract
3. Projection and identity architecture
4. Federated execution domains
5. Event Layer v1
6. Reducer integration for metadata + annotations
7. Viewer surfaces
8. Snapshot alignment
9. Notebook semantics (v0.9)
10. Follow-on surfaces (Markdown, conversation, etc.)

Every layer depends on the stability of the layer below.

---

## 5. What a New Engineer Must Understand

Three principles unlock the whole design:

### **1. Annotations replace node-type proliferation**

Anything contextual or tool-specific goes here.

### **2. Events carry all meaning**

Reducers never infer structure; they apply explicit events.

### **3. Projection is how structure enters the system**

Everything external — notebooks, files, transcripts — must be projected to
canonical form with stable identity.

Once these principles click, the architecture becomes straightforward.

---

## 6. How to Approach the Codebase

Suggested order for onboarding:

1. `schema/` (node, edge, event, projection surfaces)
2. `src/rhizome/event_log` (append/replay)
3. `src/rhizome/graph` (BackboneGraph + reducer)
4. Viewer surfaces + deterministic ordering helpers
5. Projection surfaces:
   - source-tree
   - notebook
   - conversation
6. Porcelain CLI + bundle acceptance
7. Execution domains and test fixtures

This path moves from core semantics outward to projections and tools.

---

## End of Overview
