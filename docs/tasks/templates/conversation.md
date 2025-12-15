# `<Title: conversation / chat>`

Status: Legacy template. Prefer `bugfix.md`, `feature.md`, `refactor.md`, or
`planning.md` unless conversation-specific structure is required.

Category: conversation / chat Depends on: conversation projection/reducer specs
Enables: `<CLI/TUI chat surfaces, conversation hygiene>` When to use: enforcing
conversation structure (turn ordering, context threading, clipping/windowing).

## Goal

Describe the conversation behavior to enforce (turn ordering, context threading,
clipping/windowing) and affected consumers.

## Summary

- Outcome sentence (what becomes safer/clearer for users).
- Mention projection/reducer surfaces touched.

## Identity

- file_id / human_title / stable_uuid (optional, keep slot).

## Anchors

- origin path(s) + sections.

Category: `<conversation / chat focus>`

## Goal (template)

- `<behavior to enforce; user-facing outcome>`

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

- `<edge cases or clipping/threading notes>`

## Capabilities

- Capabilities introduced (ids + rationale).

## Dependencies / Enables

- depends_on | enables | instantiates | implements: conversation specs,
  projection/reducer tasks.
- enables: conversation viewers/CLI equivalence or downstream flows.

## Lifecycle

- state; progress markers.

## Provenance

- projection origin/path; schema_version; generated_at.

## Concern refinements

- Turn ordering and sequencing rules.
- Context threading / retrieval expectations.
- Clipping/windowing policies; provenance for included snippets.
- Fixtures/demos to assert structure (e.g., CLI vs reducer equivalence).
