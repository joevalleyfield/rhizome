# Projection Workspace Boundary Guardrails

- Category: Enforcement / Projection
- Depends on: `docs/tasks/closed/workspace_root_resolution_primitive.md`
- Enables: (none)

## Motivation

Projections can read and emit events derived from filesystem state. They must
not extend jurisdiction by accident or treat external material as canonical.

## Goal

Add projection-level guardrails so projections operate only within the nearest
`.rhizome-root` and refuse to emit events outside jurisdiction.

## Deliverables

- Projection entrypoints resolve workspace context for their target roots.
- Refusal behavior when no root is discoverable or when a projection crosses a
  root boundary.
- Tests confirming nearest-root selection and refusal outside jurisdiction.

## Acceptance criteria

- Projections do not emit events outside `.rhizome-root` jurisdiction.
- Nearest-root behavior is deterministic and tested.
- No new semantics beyond `schema/workspace-root.md`.

## Non-goals

- No projection feature changes beyond boundary guarding.
- No CLI/UX changes or new configuration.

## Outcome

- Added projection boundary checks to `src/rhizome/tools/source_tree.py`.
- Added refusal coverage in `tests/cli/test_source_tree_cli.py`.
