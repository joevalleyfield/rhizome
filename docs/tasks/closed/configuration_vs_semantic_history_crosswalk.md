# Configuration vs Semantic History Crosswalk

- Category: Design / Workspace
- Depends on: (none)
- Enables: (none)

## Motivation

The configuration note emphasizes that configuration changes do not imply
semantic changes, while events remain the semantic record. We need a crosswalk
that clarifies how this framing aligns with existing operations and workspace
root policies.

Quoted anchors:

- `docs/design/workspace_configuration_projection_declaration.md`:
  "Configuration can change without implying a semantic change. Conversely,
  events can occur without changing configuration."
- `docs/design/positions/workspace_identity_projections_fidelity.md`: "Workspace
  configuration is environmental fact, not semantic fact."
- `schema/operations.md`: events are the canonical record of operations; events
  do not grant authority to projections.

## Goal

Produce a crosswalk note showing where current docs already imply this split and
where clarifications or follow-ups are needed.

## Deliverables

- Crosswalk document referencing `schema/operations.md` and
  `schema/workspace-root.md`.
- List of tensions or gaps to address in later design work.

## Acceptance criteria

- The crosswalk is descriptive and non-normative.
- It explicitly distinguishes configuration changes from semantic history.

## Non-goals

- No changes to event schemas or projection behavior.
- No configuration storage or CLI design.
