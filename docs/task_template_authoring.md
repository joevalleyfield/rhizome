# Task Template Authoring Guide

Purpose: provide consistent, reusable patterns for task templates. Every
template shares a core field set; concern-specific refinements add only what is
needed for that shape. Use the exemplar templates under `docs/tasks/templates/`
as starting points.

## Common fields (all templates)

- Title: concise, action-oriented (7–10 words); avoid repeating the path/id.
- Summary: one sentence of user-facing value and outcome.
- Identity: `file_id`, `human_title`, optional `stable_uuid` (keep the slot).
- Anchors: origin/path/section triples per schema (`anchors` array).
- Sections (task shape grammar):
  - Required: `Category`, `Goal`, `Deliverables`, `Exit Criteria`.
  - Optional: `Why This Matters`, `Non-Goals`, `Progress`, `Notes`.
  - Preserve canonical names/order; emit empty required sections rather than
    dropping them.
- Capabilities: list capability IDs introduced; note why each is added.
- Dependencies / enables: required upstream templates/capabilities; “enables”
  for downstream unlocks; include other allowed types (`implements`,
  `instantiates`) if relevant. `depends_on` and `enables` are two views of the
  same closure constraint: tasks may always be opened; `depends_on` constrains
  closure; `enables` hints at what closure unlocks; neither list must be
  exhaustive.
- Lifecycle: `state` (`draft`/`active`/`closed` etc.) and `progress` entries
  (timestamped summaries; `progress_count` is derived in the graph projection).
- Provenance/meta: projection origin/path, `schema_version`, `generated_at`.
- Tags / role: short labels (e.g., `projection`, `viewer`, `reducer`,
  `notebook`, `cli`, `flow`, `conversation`, `capability`, `onboarding`).

## Concern-specific refinements

- Projection fidelity (`projection_fidelity.md`): expected inputs/outputs,
  invariants, edge cases, sample fixtures, replay/round-trip notes; spell out
  required sections and dependencies that introduce edges (`depends_on`,
  `enables`, `instantiates`, `implements`).
- Reducer / identity alignment (`reducer_identity.md`): ID uniqueness, anchor
  rules, lineage handling, conflict resolution, reducer invariants to verify.
- Viewer / TUI surface (`viewer_tui.md`): navigation expectations, default
  filters/sorts, detail fields, lens notes, demo commands.
- Notebook / flow / data-plane (`notebook_flow.md`): container semantics,
  ordering, side effects, replay integrity, data retention.
- Conversation / chat (`conversation.md`): turn ordering, context threading,
  clipping/windowing rules, provenance of snippets.
- Capability lattice / enrichment (`capability_lattice.md`): how capabilities
  are introduced/merged, enrichment sources, lattice invariants.
- Tooling / CLI (`tooling_cli.md`): commands, required flags, error handling,
  idempotence, output artifacts.
- Onboarding / docs (`onboarding.md`): audience, pre-reqs, minimal happy path,
  checklist for contributions.

Each exemplar template contains replaceable-text prompts for these refinements.

## Selection guidance

- Pick the concern that dominates the work; if mixed, start with the higher-risk
  concern (e.g., reducer invariants over CLI polish) and layer secondary notes.
- Use tags/role to make the intent explicit and keep filters effective.
- Prefer one template per new task; if a task spans multiple concerns, note the
  secondary concern in the summary or dependencies rather than duplicating
  fields.

## Sampling existing tasks for inspiration

Current graph:
`python -m rhizome.tools.task_graph --out artifacts/task-graph.json`

Historical (example at `3bc83bd2`): unpack then generate:

```bash
git archive 3bc83bd2 docs/tasks | tar -x -C /tmp/rhizome_tasks
python -m rhizome.tools.task_graph \
  --templates-root /tmp/rhizome_tasks/docs/tasks \
  --instances-root /tmp/rhizome_tasks/docs/tasks/instances \
  --repo-root /tmp/rhizome_tasks \
  --out /tmp/rhizome_tasks/task-graph-3bc83bd2.json
```

Use `python -m rhizome.porcelain.cli tui --snapshot <artifact>` and the Task
Graph lens to browse nodes and copy patterns into the exemplars.

### Quick concern mapping examples (historical + current)

- Projection fidelity: `projection_event_mode_jsonl.md`,
  `task_graph_projection.md`.
- Reducer / identity: `annotation_reducer_integration.md`,
  `notebook_bridge_identity_semantics.md`,
  `projection_identity_architecture.md`.
- Viewer / TUI: `viewer_cli.md`, `interactive_viewer.md` (superseded),
  `identity_visual_debugger.md` (capability).
- Conversation: `conversation_cli_structural_equivalence_ft.md`,
  `tighten_conversation_projection_contract.md`.
- Notebook / flow: `flow_instantiation.md`.
- Capability lattice: `capability_lattice.md`, `capability` nodes introduced by
  templates.
- Tooling / CLI: `task_graph` CLI tasks, `snapshot_diff` prep,
  `source_tree_projection.md`.
- Onboarding / docs: `contributor_onboarding` capability;
  `Task Example Fixtures` templates for fixtures.

## Maintenance

- Keep exemplar templates minimal and focused; update them when schema fields or
  viewer expectations change.
- When a new concern emerges, add a template under `docs/tasks/templates/` and
  link it here with a one-line refinement note.
