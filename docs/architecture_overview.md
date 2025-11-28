# Rhizome Architecture Overview (Post-Reprioritization)

## Purpose

Rhizome is evolving from a simple event-driven notebook model into a general
system for representing transformations, executions, and semantic relationships
across heterogeneous sources (Markdown, notebooks, tools, renderers, etc.).  
This document provides the architectural overview that orients new engineers to
the revised design, explains the consolidated dependencies, and maps them to the
current roadmap.

The goal is clarity: **what problem we are solving**, **why the architecture is
shaped this way**, and **how the major components fit together**.

## 1. Core Insight

Rhizome must represent _structure_ and _execution_ in a way that is:

- deterministic
- replayable
- tool-agnostic
- stable under transformation and reprojection
- capable of hosting multiple parallel execution domains

The foundational insight is that **every transformation of source material is a
projection**, and **every execution is an event stream over projected
structure**.

To support this consistently, three pieces must sit at the base of the
architecture:

1. **Annotations** — the universal mechanism for attaching metadata or auxiliary
   structure to nodes.
2. **Event Metadata** — the mechanism for describing the origin, intent, and
   context of every event.
3. **Projection Identity Rules** — the mechanism that guarantees that
   reprojection is deterministic and that structural identity is stable.

These three layers support everything else in the system.

## 2. Why the Architecture Needed Revision

Early prototypes assumed:

- a small number of node types
- a thin event layer
- notebook semantics being upstream of structural semantics

Practical exploration broke these assumptions:

- Execution branching and continuation required stable identity and projection
  keys.
- Transformations (Markdown → graph, notebook → graph) generalized into a single
  projection model.
- External tools needed to generate events (federated execution domains).
- Explicit node types could not scale—annotations must absorb complexity.
- To convert rich interactions (e.g., a conversation or multi-modal session)
  into Rhizome events, we needed richer event metadata.

These pressures inverted the architecture and forced us to restructure the
roadmap around the true foundational dependencies.

The system is now **annotation-first**, **projection-centric**, and
**event-rich**.

## 3. Updated Architectural Stack

The resulting architecture is a layered system:

### **Layer 0 — Core Schemas (Node, Edge)**

Minimal structural definitions:

- Definition nodes
- Instance nodes
- Annotation nodes
- Typed edges (semantic, annotation, layout)

These remain intentionally lean.

### **Layer 1 — The Annotation Contract**

Annotations are the system’s extensibility layer:

- Addressing
- Ordering
- Stable identity
- Mutation operations (create/update/delete)
- Attachment semantics (to definitions, instances, or events)

This avoids node-type explosion and enables tools to extend structure safely.

### **Layer 2 — Event Metadata**

Each event carries structured metadata:

- projection origin
- execution domain
- continuation context
- provenance
- optional semantic intent
- arbitrary extension fields

This metadata supplies the reducer with enough context to produce stable,
deterministic structure.

### **Layer 3 — Projection & Identity**

Projection is the universal transformation mechanism:

- Markdown → graph
- Notebook → graph
- Execution logs → graph
- External tool results → graph

Projection rules define:

- identity assignment
- projection keys
- re-projection invariants
- deterministic replay
- attachment of annotations and event metadata
- anchor tuples (`origin`, `path`, `anchor`) that feed stable IDs and
  `projection_hints` / event metadata (see `schema/projection.md`)

This layer makes Rhizome deterministic and tool-agnostic.

### **Layer 4 — Federated Execution Environment**

Execution is domain-specific:

- Python kernels
- shell commands
- linters
- renderers
- custom agents

Domains emit events that conform to the event metadata and annotation contracts.

The reducer merges these coherently into the structural graph.

### **Layer 5 — Event Layer v1**

This is the first mature event layer:

- complete event schema (including annotations and metadata)
- identity rules
- continuation representation
- replay semantics
- ordering rules

Events become the sole way the graph is mutated.

### **Layer 6 — Reducers**

Reducers build the Backbone Graph from the event stream:

- deterministic application of events
- annotation integration
- projection integration
- conflict semantics
- identity preservation

Reducers are designed to be stateless and replayable.

### **Layer 7 — Viewer Surfaces**

A consistent set of representations:

- text view
- JSON view
- DOT view
- snapshot view

Viewers expose annotations, metadata, and projection information.

### **Layer 8 — Notebook Semantics**

Notebook behavior is now _downstream_ of the structural rules:

- cell identity
- execution events
- outputs
- metadata
- ordering
- replay

Notebook integration is simply “another execution domain + projection rule.”

This provides long-term stability and avoids coupling notebook logic into core
semantics.

## 4. Roadmap Mapping (High-Level)

The revised roadmap corresponds directly to the architecture layers:

1. **Annotation Contract**
2. **Event Metadata Contract**
3. **Projection + Identity Architecture**
4. **Federated Execution Architecture**
5. **Event Layer v1 (event schema upgrade)**
6. **Reducer integration for annotations & metadata**
7. **Viewer surfaces expansion**
8. **Snapshot alignment**
9. **Notebook semantics (v0.9)**

Each milestone strictly builds on the prior one — this is what guarantees
determinism and prevents future dead-ends.

## 5. What a New Engineer Must Understand

A newcomer should internalize three principles:

1. **Annotations replace node-type proliferation.**  
   Everything contextual or tool-specific comes through annotations.

2. **Events carry all meaning.**  
   Events (with metadata) are the sole mutation mechanism.  
   Reducers must be deterministic given the event sequence.

3. **Projection is how structure is generated.**  
   Projection rules are universal and must preserve identity stability across
   re-runs.

If those three ideas are understood, the rest of Rhizome naturally unfolds.

## 6. How to Approach the Codebase

A new contributor should begin with:

- `schema/node.md` and `schema/event.md` (current state)
- the revised roadmap
- the annotation and projection contracts (as they land)
- BackboneGraph reducer code
- viewer surfaces

Then progress to:

- event metadata
- federated execution
- notebook integration

This order preserves architectural intent.

# End of Overview
