# `<Title: notebook / flow / data-plane>`

Status: Legacy template. Prefer `bugfix.md`, `feature.md`, `refactor.md`, or
`planning.md` unless notebook/flow-specific structure is required.

Category: notebook / flow Depends on: `<notebook/flow specs>` Enables:
`<downstream replay/visualization>` When to use: defining notebook/flow
semantics (ordering, side effects, replay guarantees).

## Goal

State the notebook/flow behavior to codify (container semantics, ordering, side
effects, replay guarantees).

## Summary

- Outcome sentence for users/maintainers.
- Mention containers/cells/flow steps affected.

## Identity

- file_id / human_title / stable_uuid (optional, keep slot).

## Anchors

- origin path(s) + sections.

Category: `<notebook / flow / data-plane focus>`

## Goal (template)

- `<behavior to codify; user-facing outcome>`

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

- `<edge cases or data-handling notes>`

## Capabilities

- Capabilities introduced (ids + rationale).

## Dependencies / Enables

- depends_on | enables | instantiates | implements: notebook/flow specs,
  reducers, projections.
- enables: replay/visualization tasks or tooling.

## Lifecycle

- state; progress markers.

## Provenance

- projection origin/path; schema_version; generated_at.

## Concern refinements

- Container/step ordering rules and side effects.
- Data retention/cleanup expectations.
- Replay integrity checks; fixtures and commands to validate.
