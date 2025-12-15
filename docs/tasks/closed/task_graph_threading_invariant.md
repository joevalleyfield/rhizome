# Task Graph Threading Invariant Clarification

- Category: planning / docs
- Purpose: Encode the depends_on/enables closure semantics and clarify opening
  vs. closing rules in docs/templates/agent guidance.
- Horizon: Immediate clarification (no behavior change).
- Outputs: Updated schema/task shape docs, template guidance, and AGENTS note
  reflecting the invariant.
- Success signal: Future tasks treat dependencies as closure constraints (not
  opening blockers) and do not reverse edges for “correctness.”

## Goal

Inject the clarifying invariant about task graph semantics: `depends_on` and
`enables` represent the same closure constraint from opposite ends; tasks may
always be opened; `depends_on` constrains closure; `enables` hints at downstream
tasks that closure unlocks; neither field is exhaustive.

## Deliverables

- Task schema/task_shape documentation updated with the invariant adjacent to
  `depends_on` and `enables` definitions.
- Task templates updated with commented guidance in threading/graph fields to
  reinforce opening vs. closing semantics and non-exhaustive edges.
- AGENTS/README short paragraph clarifying that task graphs describe
  intent/risk/consequence, not execution order; opening is declarative, closing
  is constrained.

## Exit Criteria

- Invariant documented in schema/task shape docs and templates with minimal,
  authoritative language.
- AGENTS (or equivalent top-level doc) includes the opening-vs-closing
  distinction and intent/risk framing.
- No structural changes to task graphs or fields; guidance only.
- Instruction source recorded and traceable to this task.

## Scope

- In scope: documentation/template updates reflecting the invariant; threading
  guidance.
- Out of scope: renaming/adding fields; rewiring existing task edges; behavior
  changes.

## Messiness / Constraints

- Allowed: concise notes and commented guidance blocks.
- Not allowed: schema refactors, new fields, or treating dependencies as
  schedulers.

## Plan (lightweight)

- Update task shape/schema docs with the invariant beside
  `depends_on`/`enables`.
- Add guidance blocks to task templates near threading/graph fields.
- Add AGENTS/README note on intent vs. scheduling and opening vs. closing.

## Threading (registry and graph fields)

- file_id: task_graph_threading_invariant
- human_title: Task Graph Threading Invariant Clarification
- origin: threading_clarification.md (instruction)
- path: docs/tasks/closed/task_graph_threading_invariant.md
- section: n/a
- depends_on: none
- enables: documentation clarity for task graph semantics
- capabilities: task_graph_threading_clarity
- state: closed
