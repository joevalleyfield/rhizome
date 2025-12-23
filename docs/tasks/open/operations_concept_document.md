# Operations Concept Document

- Category: docs / architecture
- Purpose: make the implicit operations model legible without changing behavior
- Horizon: concept clarification for projection/event/edge semantics
- Outputs: concept doc grounded in A1/A2 invariants and crosswalk
- Success signal: operations are described coherently without proposing new
  behavior

## Goal

Write a concept document that explains operations as a semantic notion already
implicit in the current architecture, grounded in the A1/A2 invariants and the
crosswalk.

## Deliverables

- New concept document describing operations, their relation to identity,
  projections, events, edges, and provenance, with explicit non-goals.
- The document references A1/A2 invariants and resolves the A2 ambiguity noted
  in `tmp/crosswalk_v2.md` via clarification only.

## Exit Criteria

- The concept document treats operations as identity-attached and projection
  surfaces as expression-only.
- The document states that operations occur in time, are recorded as events, and
  yield durable edge consequences.
- The document explicitly states that projection ergonomics do not grant or
  remove operational legitimacy.
- The document introduces no new APIs, schemas, UI flows, or behavior.

## Scope

- Clarify operations vs events vs edges.
- Clarify operations vs projections (expression, not authority).
- Clarify provenance and identity relationships.
- Provide non-goals/exclusions to prevent scope creep.

## Constraints

- No new APIs, schemas, commands, or code changes.
- No redesign of selection, projections, reducers, or events.
- No UI or interaction flows.
- No conflict resolution policy details.

## Anchors

- origin: tmp/operational-equivalence-across-projections.md
- origin: tmp/source-tree-invariants.md
- path: tmp/crosswalk_v2.md

## Dependencies / Enables

- depends_on: docs/tasks/closed/projection_identity_architecture.md
- depends_on: docs/tasks/closed/porcelain_contract_normalization.md

## Lifecycle

- state: open
- progress: 2025-01-10 - task opened
