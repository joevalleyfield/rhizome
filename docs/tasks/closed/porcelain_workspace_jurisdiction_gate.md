# Porcelain Workspace Jurisdiction Gate

- Category: Enforcement / Porcelain
- Depends on: `docs/tasks/closed/workspace_root_resolution_primitive.md`
- Enables: `docs/tasks/open/tui_workspace_boundary_refusal.md`,
  `docs/tasks/open/agent_workspace_context_resolution.md`

## Motivation

Porcelain commands are the primary event-emission surface. Without a mandatory
jurisdiction check, they can silently write or import outside Rhizome control.
This task makes the workspace-resolution primitive a hard gate for all porcelain
entry points.

## Goal

Require porcelain to resolve workspace context before any canonical action and
refuse to act outside `.rhizome-root` jurisdiction.

## Deliverables

- A shared porcelain gate that calls `resolve_workspace_context` before:
  - event emission
  - canonical projections
  - imports or boundary-crossing operations
- Consistent refusal behavior when:
  - no `.rhizome-root` is discoverable
  - a path is outside the active root
- Tests covering refusal paths and a minimal happy path within jurisdiction.

## Acceptance criteria

- Every porcelain entrypoint that emits events or claims canonical meaning calls
  the workspace gate.
- Refusal is deterministic and test-validated.
- No new semantics beyond `schema/workspace-root.md` are introduced.

## Non-goals

- No CLI UX design or new flags.
- No projection behavior changes beyond gating.

## Outcome

- Added porcelain jurisdiction checks in `src/rhizome/porcelain/reload.py` and
  `src/rhizome/porcelain/cli.py`.
- Ensured porcelain emission tests cover refusal and happy paths in
  `tests/porcelain/test_reload.py`.
