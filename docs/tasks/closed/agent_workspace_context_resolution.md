# Agent Workspace Context Resolution

- Category: Enforcement / Agent
- Depends on: `docs/tasks/closed/workspace_root_resolution_primitive.md`
- Enables: (none)

## Motivation

Automation and agent workflows can act outside human context. They must obey the
same jurisdiction rules as porcelain and TUI to prevent silent canonical writes
outside Rhizome control.

## Goal

Require agents to resolve workspace context and refuse canonical actions outside
`.rhizome-root` jurisdiction.

## Deliverables

- Agent entrypoints call `resolve_workspace_context` for target paths.
- Refusal behavior when no root is discoverable or paths are outside the active
  root.
- Tests or fixtures demonstrating refusal signals for out-of-root operations.

## Acceptance criteria

- Agent workflows fail closed outside jurisdiction.
- Refusal reasons are machine-readable and stable.
- No new semantics beyond `schema/workspace-root.md`.

## Non-goals

- No new agent UX flows or configuration formats.
- No projection or porcelain changes.

## Outcome

- Added agent/automation refusal guard in
  `src/rhizome/tools/notebook_bridge.py`.
