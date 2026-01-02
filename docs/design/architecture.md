# Rhizome Architecture

Purpose: record the invariant semantic model and the separation between
canonical graph truth and projection-derived surfaces. This is the normative
design anchor for architecture-level invariants.

Rhizome is a graph-based knowledge management system. It separates the
**canonical graph** (truth) from **projections** (human interfaces).

## 1. Core Invariants

These invariants constrain the system design to prevent semantic drift.

1. **Canonical Truth Lives in the Graph.** The system of record consists of
   nodes, edges, and events. No filesystem layout, projection artifact, or cache
   is relied upon for correctness.
2. **Events Encode Intent.** Events record what was asserted (e.g., "node
   created"), not how it was interpreted.
3. **Content Is Carried by Definitions.** All payload-bearing content lives in
   Definition nodes. There is no special "message" node type.
4. **Annotations Are Metadata Only.** Annotations label or describe; they do not
   carry primary content.
5. **Derived Results Are Materializations.** Derived outputs may be persisted
   for economic reasons but are non-authoritative and invalidatable.
6. **Context Is Assembled.** Context (order, grouping, flow) is derived from
   edges by projections. It is not a stored primitive.
7. **Projections May Be Biased.** Projections can impose structure (e.g.,
   specific sorting) for usability. The ontology itself must remain neutral.
8. **Filesystem Structure Is an Affordance.** Paths and filenames help humans
   navigate but do not define identity or semantic meaning.
9. **Identity Is Independent of Presentation.** Unique IDs allow nodes to
   persist across renames, moves, and recontextualization.
10. **No Silent Semantic Promotion.** Concepts (like directory depth) do not
    become semantic truth without explicit events.
11. **No Semantic Tunneling.** Filenames, directory structure, and annotation
    bodies are affordances only; they never carry payload semantics.

## 2. Data Model

The ontology is role-based, minimizing schema constraints.

### 2.1 Nodes

Nodes represent entities that exist independently of context.

- **Definitions:** Carrier nodes for content (text, media, data). A chat message
  is simply a Definition node containing an utterance.
- **Instances:** Non-authoritative realizations that do not carry payload.
- **Identity:** Stable, opaque identifiers hidden from the user but essential
  for the system.

### 2.2 Edges

Edges represent declared relationships between nodes.

- **Semantic Edges:** Assert meaning (e.g., `derived_from`, `references`). These
  are durable and interpretation-agnostic.
- **Structural Edges:** Assert organization (e.g., `contained_in`,
  `adjacent_to`). These are often projection-relative but can be persisted.

### 2.3 Events

Events represent asserted change. They are the only write mechanism.

- **Types:** Create Node, Create Edge, Update Payload, Delete (Tombstone).
- **Replay:** The current graph state is derived by replaying the event log.

## 3. Emergent Structures

Rhizome avoids modeling interaction patterns (chat, threads) as primitives.
Instead, these structures are composed.

- **Messages:** Implemented as Definition nodes. "Message-ness" is a property of
  the projection, derived from timestamp, author, and adjacency edges.
- **Conversations:** Contextual assemblies of nodes. A projection selects a set
  of nodes and relations to render a "conversation" view.
- **Adjacency:** Treated as a signal. Projections interpret `next` / `previous`
  edges to display linear flow, but no global total order exists.

## 4. Projections and Surfaces

A **Projection** interprets the graph into a human-usable form (Surface). Intake
pipelines (external artifacts → events) are distinct and documented in
`schema/ARCHITECTURE.md`.

- **Responsibility:** Querying the graph, filtering nodes, resolving
  relationships, and rendering the view.
- **Bias:** Projections explicitly prefer certain interpretations (e.g., sorting
  by time vs. relevance). This bias is scoped to the projection configuration.
- **Primacy:** A projection may designate a "primary" structure for navigation,
  but this does not invalidate other structural views.

## 5. Filesystem Surfaces

The filesystem is a specific type of projection designed for human editing.

- **Role:** An interface for reading and writing, not a semantic authority.
- **Structure:** Directory depth maps to containment edges. Filenames are
  generated summaries, not IDs.
- **Placement:** The source-tree surface is user-visible by default under
  `nodes/` at the workspace root. Internal carrier mode under `.rhizome/` is
  exceptional (debug/transport) and must be explicitly configured; canonical
  serialization artifacts remain internal regardless of surface placement.
- **Editing:** Users edit files, rename them, and move them. These filesystem
  operations are captured as diffs.
- **Reconciliation:** Tools interpret filesystem diffs into semantic events
  (e.g., `mv file` -> `Link(new_parent) + Unlink(old_parent)`). The source-tree
  serialization limits are recorded in
  `docs/design/source_tree_serialization_contract.md`.

## 6. State Lifecycle

Data flows through a loop of ingestion, projection, and reconciliation.

### 6.1 Ingestion

Data enters via events.

- Example: A chat importer (intake pipeline) emits `CreateNode` events for
  utterances and `CreateEdge` events for their sequence.

### 6.2 Projection

The system queries the graph and renders a surface (e.g., a directory of
Markdown files).

- Structure edges determine directory layout.
- Definition payloads determine file content.

### 6.3 Interactive Editing

The user modifies the surface.

- Edits accumulate in the filesystem (Working History).
- No graph changes occur immediately.

### 6.4 Reconciliation

The user or an agent triggers a sync.

- The system computes the diff between the Surface state and the Graph state.
- Ambiguous changes (e.g., massive deletes) prompt for confirmation.
- Confirmed changes are written to the Event Log, updating the Canonical Graph.

## 7. History and Time

Rhizome stratifies history to separate rigid truth from messy human process.

1. **Canonical History:** The Event Log. Immutable, semantic, and required for
   reconstruction.
2. **Working History:** Git commits of the filesystem projection. Mutable,
   squashable, and used for undo/redo during drafting.
3. **Ephemeral Scratch:** Unsaved, in-memory state.

## 8. Data Flow Example

**Scenario:** Integrating a chat thread.

1. **Import:** The importer reads a JSON transcript and emits `CreateNode` (for
   each message) and `CreateEdge` (sequencing).
2. **View:** A projection queries these nodes. It sees the sequence edges and
   renders a `thread.md` or a directory `thread/`.
3. **Refactor:** The user moves a digression into a separate folder
   `thread/digression/`.
4. **Reconcile:** The system detects the move. It emits events:
   - `Unlink(message, thread)`
   - `Link(message, digression)`
5. **Result:** The graph now explicitly knows the structural relationship. A
   different projection (e.g., "Daily Notes") can still show the message by
   date, ignoring the folder move if irrelevant.

## 9. Design Constraints (Non-Goals)

- **Messages are not primitives.** Avoids ontologically locking typical chat
  schemas.
- **Containers are not canonical.** "Folders" are just views over containment
  edges.
- **No Global Total Order.** Ordering is always relative to a context.
- **No Fallback Nodes.** Annotations must remain metadata.
- **No Filesystem Authority.** The path on disk is never the source of truth for
  identity.

## 9.5 Canonical Serialization Residency

Canonical serialization artifacts (node files, snapshot bytes) are expected to
live under `.rhizome/` as internal storage. They exist to bound reconstruction
cost and may be partial, compacted, regenerated, or lazily updated; they are not
editing surfaces and do not grant filesystem authority.

## 10. Future Directions

- **Concurrent Layouts:** Allowing multiple filesystem projections to map the
  same content simultaneously (e.g., by-date and by-topic).
- **Context Materialization:** Caching projection results for performance.
- **History Compaction:** Snapshots to reduce event log replay time.
