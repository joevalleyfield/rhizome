# Task Template Authoring Guide

Category: Docs / Template Catalog Depends on: task_graph_projection.md,
task_template_identity.md Enables: curated task templates, contributor
onboarding, consistent task metadata

Goal Codify how task templates are authored and curated. Define common fields,
per-concern refinements, and replaceable-text instructions so new tasks can be
spawned from a small, well-understood set of templates. Use current and
historical task sets to derive exemplars and selection guidance.

Deliverables

- Authoring guide in `docs/` that lists required fields (id/title/summary,
  capabilities, dependencies/enables, lifecycle, anchors, provenance, tags/role)
  with concise instructions on how to populate each.
- Concern-specific refinements for common task shapes (projection fidelity,
  reducer/identity alignment, viewer/TUI surfaces, notebook/flow/data-plane,
  conversation/chat, capability lattice/enrichment, tooling/CLI) outlining
  additional fields or nuances per shape.
- Curated template set: one (or a small number) of exemplar templates per
  concern, distilled from closed and open tasks (including resurrected history
  for coverage), stored under `docs/tasks/templates/` or equivalent.
- Selection guidance: short “choose this template when…” notes so authors can
  pick an appropriate starting point for new tasks.
- Sampling notes: document how to regenerate the task graph (current and
  historical) and how to pull representative tasks for future refinement.

Exit Criteria A reviewer can pick a concern (e.g., projection fidelity or
reducer/identity alignment), grab the recommended template with clear fill-in
instructions, and author a new task with consistent fields and metadata. The
guide lives in docs, and exemplar templates are checked in for reuse.

Progress

- Task sets (current and historical) can be regenerated via
  `python -m rhizome.tools.task_graph ...` for sampling.
- Authoring guide drafted in `docs/task_template_authoring.md` with common
  fields, concern-specific refinements, selection guidance, sampling commands,
  and example mappings.
- Exemplar templates added under `docs/tasks/templates/` for key concerns
  (projection fidelity, reducer/identity, viewer/TUI, notebook/flow,
  conversation, capability lattice, tooling/CLI, onboarding).
