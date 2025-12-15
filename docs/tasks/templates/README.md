# Task templates

Canonical, reusable templates (include the Task Shape required sections: Goal,
Deliverables, Exit Criteria):

- `bugfix.md` — observable failure anchored on a repro.
- `feature.md` — user-visible capability with acceptance slices.
- `refactor.md` — structural change with behavior invariants.
- `planning.md` — planning/meta/arc tasks that produce clarity and follow-ups.

Use these shapes for new tasks across subsystems. If unsure, default to bugfix
(something broken) or feature (something new); use refactor only when behavior
must not change. Specialized legacy templates in this directory remain as
references only; prefer the canonical set unless a subsystem explicitly requires
a legacy shape. If you touch a legacy template, state why the canonical shapes
are insufficient.

Threading fields to keep aligned with `schema/task_*.yaml`:

- Identity: set `file_id`, `human_title`, and optional `stable_uuid` so tasks
  stay traceable if paths move.
- Anchors: set `origin`, `path`, and optional `section` to locate the
  heading/source.
- Dependencies: use typed `depends_on` edges for prerequisites; Enables: use
  `enables` edges for downstream surfaces unlocked; Capabilities: ids introduced
  or touched. `depends_on` and `enables` are the same closure constraint from
  opposite ends: tasks may always be opened; `depends_on` constrains closure;
  `enables` hints at what closure unlocks; neither list must be exhaustive.
- Lifecycle/progress: set `state` plus dated `progress` entries when they help
  track execution.
