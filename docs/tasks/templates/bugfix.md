# `<Title: defect / symptom>`

- Category: bugfix / defect
- Anchored on: `<observable failure + repro surface>`
- In scope: `<systems / flows impacted by the failure>`
- Out of scope: `<what stays unchanged beyond the fix>`
- Success signal: `<observable behavior restored or safeguarded>`

## Goal

Restore the expected behavior that is currently failing, anchored on a concrete
reproduction and observable evidence.

## Deliverables

- Minimal failing test or deterministic reproduction artifact.
- Fix that addresses the root cause, not just the symptom.
- Validation notes covering the original repro path.

## Exit Criteria

- Reproduction captured and documented in the task.
- Failing test now passes (or equivalent verification recorded).
- Guardrail/regression coverage updated to keep the behavior intact.
- Related monitoring/alerts/docs adjusted if the failure impacts them.

## Context / Evidence

- Steps to reproduce (inputs, environment, fixtures).
- Observed vs. expected behavior.
- Logs/traces/screenshots that prove the failure.

## Messiness / Constraints

- Allowed: temporary diagnostics/instrumentation removed before exit; small
  repro harnesses kept if useful.
- Not allowed: behavior changes unrelated to the failure; unverified “probably
  fixed” patches.

## Plan (optional)

- `<narrow steps to capture repro, patch, validate, and clean up>`

## Threading (registry and graph fields)

- Identity: populate `file_id`, `human_title`, and optional `stable_uuid` so the
  task stays linkable if paths move.
- Anchors: set `origin`, `path`, and optional `section` to pinpoint the source
  heading.
- Dependencies: use typed `depends_on` edges for prerequisites; Enables: use
  `enables` edges for downstream surfaces this fix unlocks. `depends_on` and
  `enables` are opposite views of the same closure constraint: tasks may always
  be opened; `depends_on` constrains closure; `enables` hints at what closure
  unlocks; neither list must be exhaustive.
- Capabilities: ids introduced or touched by the fix (optional; keep empty if
  none).
- Lifecycle/progress: set `state` plus dated `progress` entries when they help
  track execution.
