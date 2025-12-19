# Workspace Root Canonical Examples

- Category: Policy / Examples
- Enables: `docs/tasks/open/workspace_jurisdiction_realization.md`

## Motivation

Examples make the workspace jurisdiction boundary concrete without adding new
semantics. They give future tooling a shared set of layouts and expected
behavior to validate against.

## Goal

Provide small, canonical directory layouts that illustrate workspace root
jurisdiction edge cases and the required tool behavior at each boundary.

## Deliverables

- Example layouts covering:
  - Single workspace root with descendants.
  - No workspace root present.
  - Nested workspace roots as hard boundaries.
  - Explicit import crossing the boundary.
- Each example ends with a one-line required tool behavior statement.
- Examples avoid CLI flags, config schemas, or implementation detail.

## Exit Criteria

- A reader can infer boundary behavior from the examples alone.
- Examples introduce zero new semantics beyond `schema/workspace-root.md`.
