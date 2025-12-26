# Workspace Configuration and Projection Declaration (Concept)

Status: draft design note (informative, non-normative)

## Purpose

This document provides a conceptual anchor for workspace configuration and
projection declaration as environmental metadata. It is intended to help
cross-walk boundary enforcement, projection eligibility, and future
extensibility against existing invariants without constraining mechanics.

## What Workspace Configuration Is

Workspace configuration is the set of environmental facts that describe how a
workspace instance is situated and which projections are declared to interpret
its event substrate. It is not itself a projection and does not create canonical
state.

Workspace configuration defines the contextual frame in which projections may
operate and in which events are interpreted, without being part of those events
or their replay.

## What Workspace Configuration Records

Workspace configuration captures facts such as:

- Which projections are declared for the workspace instance.
- Which projection(s) are considered complete vs partial for that instance.
- Which projection contexts are eligible to express intent.
- Boundary-related facts that scope jurisdiction and eligibility.

These are environmental declarations: they describe the operating context rather
than the semantic history.

## How It Differs from Event Semantics

Events are the semantic record of operations applied to stable identities. They
are replayed to produce deterministic graph state. Workspace configuration is
not replayed and does not encode operations.

Configuration can change without implying a semantic change. Conversely, events
can occur without changing configuration. This separation keeps projection
eligibility and jurisdiction context distinct from semantic history.

## Projection Declaration and Workspace Existence

Projection declaration is the act (or fact) of naming which projection surfaces
are in scope for a workspace instance. A workspace instance exists when an event
substrate is interpreted through at least one declared projection.

Boundary markers establish jurisdiction only; they do not imply a workspace
exists, interpretation legitimacy, or synchrony. Workspace existence remains an
environmental fact and is the minimum condition for tools to act as a workspace.

Workspace existence is defined by a minimal declaration that is necessary and
sufficient:

- At least one projection is explicitly declared.
- The declared projection asserts scope over the boundary's jurisdiction.
- Each projection's role is declared (complete vs incomplete), with at least one
  complete projection required for full workspace capability.
- The declaration is environmental metadata, not an event and not replayed.

No additional requirements are implied (working tree state, DVCS checkout,
identity normalization, or similar mechanics).

This framing allows multiple workspace instances to steward the same identity
while differing in projection coverage or completeness, without treating those
differences as semantic divergence by themselves.

## Configuration Changes vs Semantic History

Changes to workspace configuration alter the context in which events are
interpreted or expressed, but they do not, by themselves, assert a semantic
transition. Configuration changes can be seen as shifts in stewardship or
projection eligibility rather than edits to the graph.

This distinction is essential for keeping boundary enforcement and projection
authority explicit without conflating them with event semantics.

## Out of Scope

- Fidelity enforcement or attestation policies.
- User experience flows or disclosure expectations.
- Storage layouts, command syntax, or tool mechanics.
- Authorization and trust models beyond existing boundary rules.

---

Intended use: conceptual reference for future mechanical design, projection
eligibility policy, and boundary enforcement cross-walks.
