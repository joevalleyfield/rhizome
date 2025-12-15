# `<Title: refactor / structural change>`

- Category: refactor (behavior preserved)
- Scope: `<modules/flows being reorganized>`
- Invariants: `<behaviors and interfaces that must remain unchanged>`
- Risks: `<regression vectors to watch>`
- Success signal: `<structural outcome with behavior parity>`

## Goal

Improve structure, clarity, or boundaries without changing observable behavior.

## Deliverables

- Refactored structure (modules, names, boundaries) with rationale.
- Equivalence evidence: passing tests, replay/fixture parity, or diffable
  outputs.
- Follow-up notes for any deferred cleanups discovered during the refactor.

## Exit Criteria

- Invariants validated (tests unchanged except for better coverage/fixtures).
- Dead code and obsolete paths removed or flagged for follow-up.
- Tooling/docs aligned if structure or layout changed.

## Constraints / Invariants

- User-visible behavior remains the same; document the specific invariants being
  preserved.
- External interfaces and data shapes stay stable unless explicitly carved out.
- State migrations, if any, must be proven behaviorally neutral.

## Messiness / Constraints

- Allowed: temporary shims or adapters to keep interfaces stable during the
  change, removed before exit.
- Not allowed: behavior changes; opportunistic feature work; unvalidated
  migrations.

## Plan (optional)

- `<sequence to create seams, move code, prove equivalence, and remove shims>`

## Threading (registry and graph fields)

- Identity: populate `file_id`, `human_title`, and optional `stable_uuid` so the
  template stays traceable if moved.
- Anchors: set `origin`, `path`, and optional `section` to locate the
  heading/source.
- Dependencies: use typed `depends_on` edges for prerequisites or guarded flows;
  Enables: use `enables` edges for downstream surfaces that benefit once the
  refactor lands. `depends_on` and `enables` are opposite views of the same
  closure constraint: tasks may always be opened; `depends_on` constrains
  closure; `enables` hints at what closure unlocks; neither list must be
  exhaustive.
- Capabilities: ids clarified or kept stable by structural changes (optional;
  keep empty if none).
- Lifecycle/progress: set `state` plus dated `progress` entries when they help
  track execution.
