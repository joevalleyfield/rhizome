# Architecture Crosswalk (Rhizome Architecture → System Surface)

Purpose: map `docs/design/architecture.md` to concrete structures, events,
projection responsibilities, filesystem behavior, and reconciliation logic. This
is a design crosswalk, not a specification or implementation plan.

## Invariant → Design Implications

### Canonical Truth Lives in the Graph

- Canonical: `schema/node.md`, `schema/edge.md`, `schema/event.md`,
  `schema/snapshot.md`.
- Derived: all projection outputs, filesystem artifacts, caches.
- Implication: tools and projections must treat events as the sole write path to
  canonical state.

### Events Encode Intent

- Canonical: `schema/event.md`, `schema/reducer.md`.
- Implication: filesystem diffs and UI actions must be reconciled into events,
  not into direct graph mutation.

### Content Is Carried by Definitions

- Canonical: `schema/node.md` (node types).
- Implication: payload-bearing materialization must map to Definition nodes; no
  message-specific node type.

### Annotations Are Metadata Only

- Canonical: `schema/annotation.md`, `schema/edge_annotation.yaml`.
- Projection-scoped: annotations may label or describe but must not carry
  payload.

### Context Is Assembled

- Derived: ordering, grouping, and conversation structure are projection
  outputs, not stored primitives.
- Canonical: structural edges in `schema/edge.md` are allowed, but context is
  still projection-derived.

### Projections May Be Biased

- Canonical: `schema/projection.md`.
- Implication: projection bias is configuration, not ontology; bias remains
  projection-scoped.

### Filesystem Structure Is an Affordance

- Canonical: `schema/source-tree-projection.md`,
  `schema/source_tree_conveyance.md`.
- Implication: paths are not identity; identity is stable and separate.

### Identity Is Independent of Presentation

- Canonical: `schema/node.md` (node id), `schema/edge.md` (edge id),
  `schema/snapshot.md`.
- Implication: moves/renames must preserve identity via events.

### No Silent Semantic Promotion

- Canonical: `schema/event.md`.
- Implication: directory depth, filename changes, and layout do not become
  semantic truth without explicit events.

## Concept → Data Model Mapping

### Canonical Graph

- Data model: `schema/node.md`, `schema/edge.md`, `schema/event.md`.
- Reducer: `schema/reducer.md` for event replay into graph state.

### Definitions (Payload Carriers)

- Data model: `schema/node.md` (Definition type).
- Projection obligation: content materialization must preserve Definition type.

### Annotations (Metadata)

- Data model: `schema/annotation.md`.
- Projection obligation: annotations decorate; they are not payload carriers.

### Semantic Edges

- Data model: `schema/edge.md` (semantic roles, durable meaning).
- Canonical: edges are explicit events, not inferred from layout.

### Structural Edges

- Data model: `schema/edge.md` (structural roles such as containment/adjacency).
- Derived: projections may emit or interpret structural edges, but semantics
  remain explicit.

## Projection Responsibility Matrix

### Source-Tree Projection

- Responsibility: universal carrier surface; stable identity and metadata
  adjacency (`schema/source-tree-projection.md`,
  `schema/source_tree_conveyance.md`,
  `docs/design/source_tree_affordance_contract.md`).
- Boundary: filesystem layout is affordance only; no identity or semantic
  authority (`docs/design/semantic_assumptions.md`,
  `docs/design/completeness_model.md`).

### Conversation Projection

- Responsibility: render conversation views from Definitions and adjacency edges
  (`schema/conversation-projection.md`).
- Boundary: message-ness is derived; no message node type.

### Notebook / Execution Projections

- Responsibility: render cell/execution surfaces as projections
  (`schema/notebook-projection.md`, `schema/events/execution.md`).
- Boundary: execution structure is projection-scoped.

## Filesystem Action → Event Translation

### File Create (New Payload)

- Source-tree planner emits `node_created` with Definition payload.
- Identity is assigned and persisted via events.

### File Edit (Payload Update)

- Source-tree planner emits `node_updated` for Definition nodes.

### File Move / Rename

- Reconciliation emits structural edge updates (unlink/link containment or
  adjacency). Identity stays stable; path is not semantic.

### File Delete

- Reconciliation emits `node_deleted` (tombstone intent), not implicit removal.

## Canonical vs Derived vs Projection-Scoped

### Canonical

- Nodes, edges, events, snapshots.
- Definition payloads (sole payload carriers).
- Stable identities.

### Derived

- Conversations, ordering, grouping, context, workflows.
- File layout, directory structure, filenames.
- Projection caches, materialized views.

### Projection-Scoped

- Sorting bias, adjacency interpretation, view-specific structure.
- Primary navigation structures within a projection.

## Open Design Choices / Underspecified

- Structural edge role taxonomy beyond the existing roles in `schema/edge.md`.
- Rules for ambiguous reconciliation (e.g., mass deletes confirmation policy).
- Projection-specific bias configuration formats.

## Conflict / Gap Notes

- Any code or docs treating messages as a node type conflicts with the
  architecture. Definitions are the sole payload carrier by design.
- Any projection or filesystem behavior that treats layout as canonical truth
  violates the filesystem affordance constraint.
