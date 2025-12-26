# Event Substrate Outside Workspace (Policy Question)

- Category: Design / Workspace
- Depends on: (none)
- Enables: (none)

## Motivation

The DPR flags the open question of whether event-only substrates should exist
outside a workspace context. Current boundary rules treat the workspace root as
jurisdiction for canonical meaning.

Quoted anchors:

- `docs/design/positions/workspace_identity_projections_fidelity.md`: "Whether
  event-only substrates should ever exist outside a workspace context."
- `schema/workspace-root.md`: canonical meaning and provenance enforcement apply
  only within jurisdiction.

## Goal

Capture the policy question, its implications for boundary enforcement, and the
options for interpretation without committing to mechanics.

## Deliverables

- Design note enumerating possible stances and their tradeoffs.
- Explicit statement of how each stance would interact with jurisdiction
  invariants.

## Acceptance criteria

- The document remains a question framing, not a decision.
- It avoids CLI, storage, or implementation details.

## Non-goals

- No changes to refusal behavior or event admission gates.
- No new tooling or configuration introduced.
