# `<Title: projection fidelity task>`

Status: Legacy template. Prefer `bugfix.md`, `feature.md`, `refactor.md`, or
`planning.md` unless projection-specific structure is required.

Category: projection / schema Depends on: `<upstream templates/caps>` Enables:
`<downstream>` When to use: validating projection outputs/invariants or
round-trip fidelity for a surface.

## Goal (template)

Describe the projection fidelity objective in one or two sentences. Mention the
artifact(s) to be validated and the expected invariant (round-trip, coverage,
edge cases).

## Summary

- Outcome-focused sentence (what improves for users/maintainers).
- Note primary artifact(s) (e.g., snapshot JSON, CLI projection).

## Identity

- file_id: `<docs/tasks/.../slug.md>`
- human_title: `<human-friendly title>`
- stable_uuid: `<optional>`

## Anchors

- origin: `<path to source doc>`
- section: `<section anchor(s)>`

## Goal

- `<what projection behavior to enforce; user-facing outcome>`

## Deliverables

- `<specific artifacts, tests, commands>`

## Exit Criteria

- `<observable checks for completion>`

## Why This Matters (optional)

- `<context for risk/impact>`

## Non-Goals (optional)

- `<what is out of scope>`

## Progress (optional)

- `<timestamped summaries if needed>`

## Notes (optional)

- `<implementation notes or edge cases>`

## Capabilities

- Introduced capabilities (ids + why they exist).

## Dependencies / Enables

- depends_on | enables | instantiates | implements: <templates/capabilities
  required>
- enables: `<follow-on capability or task>`

## Lifecycle

- state: draft | active | closed
- progress entries (timestamp + summary; optional percent)

## Provenance

- projection origin/path; schema_version; generated_at.

## Concern refinements

- Inputs/outputs to validate (formats, schema versions).
- Invariants: ordering, bijection rules, losslessness, error handling.
- Fixtures/demos: commands to regenerate projection and compare (e.g.,
  `python -m rhizome.tools.task_graph ...`).
