# Task Shape Projection

## Summary

- Authored `schema/task_shape.yaml` with required/optional slots, canonical
  names, ordering rules, and normalization hints for the Task Shape grammar.
- Drafted `schema/task_template.yaml` to couple the grammar with identity and
  dependency/capability structures in the canonical projection.
- Implemented grammar-driven parsing in `rhizome.task_templates` that normalizes
  headings, inserts required placeholders, and feeds CLI/TUI consumers.
- Added regression coverage under `tests/tasks/test_template_projection.py` and
  `tests/rhizome_tui/test_task_template_projection.py` to lock in normalization
  and ordering behavior.

## Outcome

- Template grammar is now deterministic and enforced across projections, giving
  registry and viewer surfaces a stable canonical shape.
