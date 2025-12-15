# `<Title: feature / capability>`

- Category: feature / capability
- Outcome: `<user-visible behavior or artifact>`
- In scope: `<surfaces, users, flows this feature touches>`
- Out of scope: `<explicitly deferred behaviors or variants>`
- Success signal: `<how users tell it works>`

## Goal

Deliver a specific, user-visible capability with clear acceptance conditions and
edge cases.

## Deliverables

- Working capability or flow demonstrable from the user surface.
- Acceptance checks (feature tests, fixtures, or manual script) tied to the
  scenarios.
- Minimal documentation update so intent is discoverable.

## Exit Criteria

- Acceptance scenarios pass (automated where practical).
- Behavior is observable and documented (help text, README snippet, or changelog
  note).
- Backward compatibility and migration notes captured if behavior overlaps
  existing paths.

## Intent / Scenarios

- Primary scenario(s) with inputs and expected outcomes.
- Edge cases and error handling that must be covered.
- Dependencies or enabling work that must land first.

## Messiness / Constraints

- Allowed: incremental delivery with behind-a-flag or scaffolded UI, provided
  acceptance is testable.
- Not allowed: silent scope creep; partial behavior without a contained
  acceptance slice.

## Plan (optional)

- `<slice the feature into testable increments; land thin verticals>`

## Threading (registry and graph fields)

- Identity: populate `file_id`, `human_title`, and optional `stable_uuid` so the
  template stays traceable if moved.
- Anchors: set `origin`, `path`, and optional `section` to locate the
  heading/source.
- Dependencies: use typed `depends_on` edges for prerequisites; Enables: use
  `enables` edges for downstream surfaces this feature unlocks. `depends_on` and
  `enables` are opposite views of the same closure constraint: tasks may always
  be opened; `depends_on` constrains closure; `enables` hints at what closure
  unlocks; neither list must be exhaustive.
- Capabilities: ids introduced or expanded by this feature.
- Lifecycle/progress: set `state` plus dated `progress` entries when they help
  track execution.
