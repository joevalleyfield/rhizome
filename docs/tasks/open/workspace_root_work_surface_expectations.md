# Workspace Root Work-Surface Expectations

- Category: Policy / Work Surfaces
- Enables: `docs/tasks/open/workspace_jurisdiction_realization.md`

## Motivation

Work surfaces must sense jurisdiction consistently so that tools refuse or
fence operations outside a workspace boundary without inventing new semantics.

## Goal

Document expectations for editor/LSP, CLI/TUI, and agent workflows in terms of
jurisdiction sensing and refusal behavior.

## Deliverables

- Editor/LSP expectations for detecting workspace roots and refusing to act
  outside jurisdiction.
- CLI/TUI expectations for boundary sensing and refusal behavior.
- Agent workflow expectations for jurisdiction detection, import requirements,
  and refusal outside roots.
- Explicit non-goals mirroring the policy constraints.

## Exit Criteria

- A reader can infer correct tool posture at the boundary for each surface.
- The expectations introduce zero new semantics beyond
  `schema/workspace-root.md`.
