# `<Title: tooling / CLI>`

Status: Legacy template. Prefer `bugfix.md`, `feature.md`, `refactor.md`, or
`planning.md` unless tooling/CLI-specific structure is required.

Category: tooling / CLI Depends on: `<related specs/tasks>` Enables:
`<user-visible commands or pipelines>` When to use: adding or fixing CLI/tooling
behavior, commands, or artifacts for users.

## Goal

Describe the CLI/tooling capability to add or fix, including target users and
expected outputs/artifacts.

## Summary

- Outcome sentence (what users can do).
- Mention primary command(s) and artifacts.

## Identity

- file_id / human_title / stable_uuid (optional, keep slot).

## Anchors

- origin path(s) + sections.

Category: `<tooling / CLI focus>`

## Goal (template)

- `<command capability; user-facing outcome>`

## Deliverables

- `<artifacts/tests/fixtures>`

## Exit Criteria

- `<observable checks>`

## Why This Matters (optional)

- `<risk/impact rationale>`

## Non-Goals (optional)

- `<what is out of scope>`

## Progress (optional)

- `<timestamped summaries if needed>`

## Notes (optional)

- `<edge cases; idempotence/error handling notes>`

## Capabilities

- Capabilities introduced (ids + rationale).

## Dependencies / Enables

- depends_on | enables | instantiates | implements: relevant specs,
  reducers/projections.
- enables: downstream workflows or docs.

## Lifecycle

- state; progress markers.

## Provenance

- projection origin/path; schema_version; generated_at.

## Concern refinements

- Command syntax (required/optional flags), idempotence, error handling.
- Inputs/outputs and locations (artifacts).
- Tests/demos (e.g., `python -m rhizome.tools.<cmd> ...`).
