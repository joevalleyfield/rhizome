# Workspace Existence vs Boundary Semantics Crosswalk

- Category: Design / Workspace
- Depends on:
  `docs/tasks/open/workspace_projection_declaration_registry_concept.md`
- Enables: (none)

## Motivation

The DPR asserts workspace existence depends on declared projections, while
`schema/workspace-root.md` defines jurisdiction via the boundary marker. We need
an explicit crosswalk to reconcile these positions and identify gaps.

Quoted anchors:

- `docs/design/positions/workspace_identity_projections_fidelity.md`: "A
  workspace exists only if at least one projection is declared."
- `schema/workspace-root.md`: "A Rhizome workspace root is an explicit marker
  that declares jurisdiction over a filesystem tree."

## Goal

Produce a crosswalk document clarifying how boundary markers and projection
registration relate to workspace existence, jurisdiction, and eligibility.

## Deliverables

- Crosswalk note that lists aligned points, tensions, and open questions.
- Recommendations for where the clarified rule should live (design note or
  schema document).

## Acceptance criteria

- The crosswalk is descriptive, not normative.
- It explicitly distinguishes boundary jurisdiction from projection existence.
- It lists any unresolved contradictions for follow-up.

## Non-goals

- No implementation changes or new policy enforcement.
- No new storage or CLI semantics.
