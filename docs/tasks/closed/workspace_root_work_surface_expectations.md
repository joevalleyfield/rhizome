# Workspace Root Work-Surface Expectations

- Category: Policy / Work Surfaces
- Enables: `docs/tasks/open/workspace_jurisdiction_realization.md`

## Motivation

Work surfaces must sense jurisdiction consistently so that tools refuse or fence
operations outside a workspace boundary without inventing new semantics.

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

## Work-Surface Expectations

Editor / LSP

- Must detect the nearest workspace root for any file it attempts to edit or
  index with canonical meaning.
- Must refuse or fence actions that would emit events or imply canonical meaning
  outside jurisdiction.
- May read external material for context but must not attribute provenance or
  canonical status to it.

CLI / TUI

- Must refuse to write events or claim canonical meaning outside a workspace
  root.
- Must treat nested roots as hard boundaries and require explicit import to
  cross them.
- Must surface jurisdiction boundaries as part of any operation that would
  otherwise cross them (without introducing new flags or config).

Agent / Automation

- Must locate and respect the nearest workspace root before emitting events or
  transforming state.
- Must treat external material as inert until explicitly imported with
  provenance.
- Must fail closed when no workspace root is discoverable.

## Non-Goals

- No new schema, CLI design, UX flows, or configuration formats.
- No changes to projection, porcelain, identity, authorization, or persistence
  semantics beyond `schema/workspace-root.md`.

## Exit Criteria

- A reader can infer correct tool posture at the boundary for each surface.
- The expectations introduce zero new semantics beyond
  `schema/workspace-root.md`.

## Outcome

- Documented work-surface expectations in
  `docs/design/workspace_root_work_surface_expectations.md`.
