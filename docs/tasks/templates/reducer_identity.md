# `<Title: reducer / identity alignment>`

Status: Legacy template. Prefer `bugfix.md`, `feature.md`, `refactor.md`, or
`planning.md` unless reducer/identity-specific structure is required.

Category: reducer / identity Depends on: `<identity rules/spec>` Enables:
`<downstream validation or tooling>` When to use: aligning reducer invariants
with identity/anchor rules or resolving conflicts.

## Goal

State the reducer/identity alignment to achieve (ID uniqueness, anchor fidelity,
lineage handling) and the affected surfaces.

## Summary

- Outcome sentence for users/maintainers.
- Mention reducer invariants and identity model touchpoints.

## Identity

- file_id / human_title / stable_uuid (optional, keep slot).

## Anchors

- origin path(s) + sections.

Category: `<reducer / identity focus>`

## Goal (template)

- `<alignment objective; user-facing outcome>`

## Deliverables

- `<artifacts/tests/fixtures to prove alignment>`

## Exit Criteria

- `<observable checks>`

## Why This Matters (optional)

- `<risk/impact rationale>`

## Non-Goals (optional)

- `<what is out of scope>`

## Progress (optional)

- `<timestamped summaries if needed>`

## Notes (optional)

- `<edge cases or implementation notes>`

## Capabilities

- Capabilities introduced (ids + rationale).

## Dependencies / Enables

- depends_on | enables | instantiates | implements: identity specs, reducer
  docs, related tasks.
- enables: downstream projections/viewers/tools.

## Lifecycle

- state; progress markers.

## Provenance

- projection origin/path; schema_version; generated_at.

## Concern refinements

- ID uniqueness rules, anchor requirements, lineage handling.
- Conflict resolution strategy and detection hooks.
- Reducer invariants to assert; test fixtures and replay commands.
