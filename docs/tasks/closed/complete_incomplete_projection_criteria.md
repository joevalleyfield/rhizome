# Complete vs Incomplete Projection Criteria (Concept)

- Category: Design / Projections
- Depends on: (none)
- Enables: (none)

## Motivation

The DPR distinguishes complete vs incomplete projections and notes complete
projections are "normally n = 1" but not axiomatic. The semantic assumptions
already define global completeness for the source-tree projection, and we need a
conceptual criteria note that stays non-normative.

Quoted anchors:

- `docs/design/positions/workspace_identity_projections_fidelity.md`: "Complete
  projections provide a full snapshot representation" and "Normally n = 1 at any
  given time (contingent, not axiomatic)."
- `docs/design/semantic_assumptions.md`: "The source-tree projection (Pₛ) is
  globally complete" and "Any other projection that achieves the same
  completeness is equally authoritative by construction."

## Goal

Draft a concept note describing how completeness is characterized, without
assigning enforcement or changing invariants.

## Deliverables

- Informative criteria for "complete" vs "incomplete" projections.
- Crosswalk note relating the criteria to A1/A2 assumptions.
- Explicit statement that criteria do not enforce behavior.

## Acceptance criteria

- The note is descriptive and avoids prescriptive rules.
- It clarifies how completeness relates to intent-bearing surfaces.

## Non-goals

- No changes to projection schemas or reducers.
- No selection of a single authoritative projection by policy.
