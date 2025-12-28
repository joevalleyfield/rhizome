# Architecture Alignment Proposal (Resolved Positions)

Purpose: reconcile the architecture documents by recording resolved positions
and separating newly discovered ontology from alignment work. This is a closure
artifact, not an ongoing debate.

Scope documents:
- docs/design/architecture.md
- schema/ARCHITECTURE.md
- docs/architecture_overview.md
- docs/design/architecture_crosswalk.md

## Conflict Zones and Resolutions

### 1) Node Kinds and Payload Carriers

Observed divergence:
- docs/design/architecture.md: Definitions are the sole payload carriers; no
  special message node type.
- schema/ARCHITECTURE.md: Backbone graph includes Definition, Instance, and
  Annotation nodes.
- docs/architecture_overview.md: annotations are the extensibility layer.

Resolution:
- Primary semantic payload lives only in Definition nodes.
- Instance nodes do not introduce meaning and do not carry payload.
- Derived results are materializations, not payload-bearing semantic nodes.

Closed questions:
- Definition-only payload is a hard invariant.
- Instances are non-payload and non-authoritative.
- Annotations never carry primary content.

### 2) Role of Annotations

Observed divergence:
- docs/design/architecture.md: annotations are metadata only.
- docs/architecture_overview.md: annotations are the extensibility layer and
  carry context.
- schema/ARCHITECTURE.md: annotations include narrative/layout/provenance.

Resolution:
- Annotations are strictly non-authoritative metadata.
- Annotations may record provenance, observations, metrics, narrative.
- Annotations may not be the sole carrier of information required for replay.

Closed questions:
- Context is derivable or observational; it is not semantic.
- Annotation guardrails prevent payload or dependency promotion.

### 3) Projection Directionality and Authority

Observed divergence:
- docs/design/architecture.md: projections interpret the graph into surfaces.
- schema/ARCHITECTURE.md: projection surfaces canonicalize external artifacts
  into events.
- docs/architecture_overview.md: projections are the front door to canonical
  state.

Resolution:
- "Projection" is split into two roles:
  - Render projections (semantic to surface).
  - Intake pipelines (external artifact to events).
- Only intake pipelines emit canonical events.
- Render projections have zero semantic authority.

Closed questions:
- Projection is a boundary distinction, not shared authority.

### 4) Conversation / Message Modeling

Observed divergence:
- docs/design/architecture.md: messages are Definitions; no message node type.
- docs/architecture_overview.md: conversation projection can emit message events
  or annotation nodes.

Resolution:
- Messages are Definition nodes.
- Conversation structure is derived (edges, order, context).
- Conversation projections may emit annotations for context, but payload remains
  in Definitions.

Closed questions:
- Message payloads never live in annotations or instances.

## Ontological Clarifications (Discovered, Not Debated)

These items are newly discovered concepts that should live outside alignment
work so they do not leak back into architecture disputes.

- Materializations: derived, meaning-bearing results that are non-authoritative,
  persisted for economic reasons, invalidatable, and never sufficient to
  reconstruct meaning alone.
- Semantic resources vs execution context: external artifacts referenced by
  Definitions are semantic dependencies; runtime state is not. Replay failure
  due to missing resources is distinct from execution error.
- Execution metrics: metrics describe realization, not meaning. They attach to
  execution to materialization edges to enable cost-aware caching and
  recomputation policy.

## Placement Commitments (Homes)

- Definitions / Instances / Materializations ontology: docs/design/architecture.md.
- Materializations concept: docs/design/materialization_model.md.
- External artifacts as semantic resources: source-tree + ingestion docs.
- Execution metrics and cost: execution engine / pipeline docs.
- Annotation guardrails: annotation semantics doc (or appendix).

## Alignment Statement (Applied Going Forward)

- This document assumes Definitions are the only semantic payload carriers.
- Derived results are treated as materializations.
- "Projection" is render-only; intake pipelines handle canonicalization.

- Determinism: replay of the event log yields the same Backbone Graph.
- Payload carrier clarity: only explicitly approved node kinds carry payload.
- Projection authority boundaries: projections do not silently promote layout to
  canonical meaning.
- Compatibility with source-tree universal carrier constraints.
- Compatibility with "annotations are metadata" guardrail (if retained).

## Proposed Decision Process (Open)

1) Confirm which documents are authoritative per topic (node kinds, projection
   authority, annotation semantics).
2) Choose a reconciliation frame for each conflict zone.
3) Update the non-authoritative docs to align with the chosen frames.
4) Record any residual open questions in docs/design/open_questions_digest.md.

No decisions are made here; this document is a review aid.
