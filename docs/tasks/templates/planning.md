# `<Title: planning / arc>`

- Category: planning / meta / arc
- Purpose: `<decision or plan to produce>`
- Horizon: `<scope and timeframe>`
- Outputs: `<plans, task list, roadmap edits>`
- Success signal: `<what clarity or alignment looks like>`

## Goal

Produce a clear plan, decision record, or task breakdown that others can execute
without additional context.

## Deliverables

- Plan/decision artifact (e.g., task files, roadmap/status updates, RFC
  outline).
- Risks, assumptions, and open questions captured with owners or follow-up
  tasks.
- Next steps sequenced and sized enough to start execution.

## Exit Criteria

- One or more executable follow-up tasks are filed, linked, and ready to start.
- Decisions and rationale recorded where stakeholders look (task files,
  docs/roadmap/status).
- Follow-up tasks filed and linked; owners and acceptance expectations clear.
- Ambiguities and deferments documented so future work is bounded.

## Scope

- Questions to resolve and decisions to make.
- Inputs to consider (prior tasks, incidents, metrics, constraints).
- What is explicitly out of scope for this planning slice.

## Messiness / Constraints

- Allowed: iterative drafts and notes while converging; scope may tighten as
  clarity improves.
- Not allowed: burying decisions in chat; unowned follow-ups; orphaned drafts
  without exit state.

## Plan (optional)

- `<short outline of sessions, inputs to review, and artifacts to publish>`

## Threading (registry and graph fields)

- Identity: populate `file_id`, `human_title`, and optional `stable_uuid` so the
  template stays traceable if moved.
- Anchors: set `origin`, `path`, and optional `section` to locate the
  heading/source.
- Dependencies: use typed `depends_on` edges for inputs or prior decisions;
  Enables: use `enables` edges for the tasks/flows this plan spawns.
  `depends_on` and `enables` are opposite views of the same closure constraint:
  tasks may always be opened; `depends_on` constrains closure; `enables` hints
  at what closure unlocks; neither list must be exhaustive.
- Capabilities: ids clarified or introduced by the planning arc (optional; keep
  empty if none).
- Lifecycle/progress: set `state` plus dated `progress` entries when they help
  track execution.
