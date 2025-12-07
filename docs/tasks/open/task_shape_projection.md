# Task Shape Projection

Category: Projection Layer / Schema Depends on: task-template-projection.md
Enables: template validation, codex-assisted authoring

Goal Define the canonical grammar for task templates (required/optional
sections, field names, normalized order) and document it as a projection
artifact consumed by tooling.

Deliverables

- Create `schema/task_shape.yaml` that captures the required/optional sections
  and canonical naming.
- Implement a projection that renders the grammar deterministically for
  downstream consumers.
- Add tests that cover heading normalization, field mapping, and ordering
  guarantees.

Exit Criteria Template grammar is stable, deterministic, and referenced by the
registry.

Progress

- Drafted `schema/task_shape.yaml` with the required/optional slots, canonical
  names, ordering rules, and normalization hints that form the Task Shape
  grammar referenced by this task.
- Drafted `schema/task_template.yaml` to capture how the grammar, identity
  triple, and dependency/capability structures must appear in the canonical
  projection.
- Implemented a grammar-driven parser in `rhizome.task_templates` that
  normalizes section headings, inserts required placeholders, and feeds the
  CLI/TUI plus tests under `tests/tasks/test_template_projection.py` and
  `tests/rhizome_tui/test_task_template_projection.py`.
