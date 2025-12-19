# Workspace Root Resolution Primitive

- Category: Enforcement / Core plumbing
- Depends on: `docs/tasks/closed/workspace_jurisdiction_realization.md`
- Enables: `docs/tasks/open/porcelain_workspace_jurisdiction_gate.md`,
  `docs/tasks/open/tui_workspace_boundary_refusal.md`,
  `docs/tasks/open/agent_workspace_context_resolution.md`,
  `docs/tasks/open/projection_workspace_boundary_guardrails.md`

## Motivation

Workspace jurisdiction is now defined in policy and examples, but there is no
single executable choke-point where tools must prove jurisdiction before acting.
Without a shared primitive, refusal logic will drift across surfaces and allow
silent violations. This task introduces the smallest enforceable gate so future
work can uniformly depend on it.

## Goal

Introduce a pure workspace-resolution primitive that determines jurisdiction for
any path and encodes refusal conditions without adding new semantics.

## Deliverables

- A small, pure module (e.g. `src/rhizome/workspace/` or equivalent) that
  exposes:
  - `resolve_workspace_context(path) -> WorkspaceContext`.
- `WorkspaceContext` includes:
  - `root_path | None` (nearest governing root if any)
  - `in_jurisdiction: bool`
  - `reason` (machine-readable refusal/allowance code)
- Table-driven unit tests covering the canonical examples:
  - no root present
  - single root
  - nested roots
  - explicit import boundary crossing
- Minimal integration contract (docstring or README note) stating:
  - all tools that emit events must call this primitive
  - bypassing it is a bug

## Acceptance criteria

- Tests assert refusal signals, not side effects.
- Behavior matches `schema/workspace-root.md` and the canonical examples without
  introducing new semantics.
- The module is pure and deterministic; it does not perform I/O beyond
  filesystem traversal required to locate a root.
- The contract is explicit enough that downstream work can treat this as the
  mandatory gate for canonical actions.

## Non-goals

- No CLI/UX changes.
- No projection or porcelain changes.
- No new schema or configuration formats.
- No identity, authorization, or persistence rules.

## Outcome

- Added workspace resolution primitive in `src/rhizome/workspace/resolution.py`.
- Exported the primitive from `src/rhizome/workspace/__init__.py`.
- Added jurisdiction resolution tests in
  `tests/workspace/test_workspace_resolution.py`.
