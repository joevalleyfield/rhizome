# Task Graph Flexible Inputs

Category: tooling / CLI Depends on: task_graph_projection.md, task_template_catalog.md Enables: richer task graph generation modes
When to use: adding or refining CLI/tooling to accept multiple input modes for task graph generation.

## Goal
Make curated templates the default template source and treat project tasks as instances. Allow explicit selection of other instance sources (serialized JSON/YAML catalogs) and keep flags/globs so users can mix modes without code edits.

## Summary
- Outcome sentence (what users can do): generate task graphs from authored templates, serialized instances, and/or project tasks as instances with clear flags.
- Mention primary command(s) and artifacts: `python -m rhizome.tools.task_graph ...` with new flags.

## Identity
- file_id: docs/tasks/open/task_graph_flexible_inputs.md
- human_title: Task Graph Flexible Inputs
- stable_uuid: null

## Anchors
- origin: docs/tasks/open/task_graph_flexible_inputs.md
- section: Goal

## Capabilities
- cap:task-graph-flexible-inputs (introduces flexible input modes and tasks-as-instances default for the task graph generator)

## Dependencies / Enables
- depends_on: task_graph_projection.md, task_template_catalog.md
- enables: downstream task graph consumers (CLI/TUI) to target curated templates plus project tasks-as-instances cleanly.

## Lifecycle
- state: draft
- progress: []

## Provenance
- projection_origin: markdown
- projection_path: docs/tasks/open/task_graph_flexible_inputs.md
- schema_version: task_template:v0
- generated_at: <fill on projection>

## Deliverables
- Extend `rhizome.tools.task_graph` to support:
  - Default templates root = `docs/tasks/templates` (authored templates).
  - Default instances root = `docs/tasks/open|closed` (project tasks as instances).
  - Optional `--instances-root` override and `--instances-catalog` to ingest serialized JSON/YAML instances.
  - Optional `--templates-catalog` to ingest a serialized template catalog without sweeping the filesystem.
  - Optional `--templates-root` override if someone wants legacy behavior.
  - Optional exclude globs to skip skeletons when sweeping broader roots.
- Update task graph projection tests to cover new modes (templates-only, templates+instances, tasks-as-instances).
- Document usage in `docs/task_template_authoring.md` and CLI help; include example commands for each mode.

## Exit Criteria
- Users can generate a task graph from curated templates and (a) project tasks as instances by default, (b) serialized instances, with documented flags for overrides.
- CLI help reflects new defaults/options; tests cover the modes.

## Why This Matters
- Keeps authored templates separate from project tasks, avoids polluting the template set, and enables richer instance ingestion without code edits.

## Non-Goals
- Changing the task graph schema itself; this is wiring/options work.

## Notes
- Prefer minimal flag surface; defaults should remain backward-compatible (`--templates-root docs/tasks`, `--instances-root docs/tasks/instances`).
