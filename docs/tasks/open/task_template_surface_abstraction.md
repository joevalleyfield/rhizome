# Task Template Surface Abstraction

Category: Projection Layer / Ingestion Depends on: task_shape_projection.md
Enables: multi-surface authoring, notebook/interactive task creation

Goal Decouple the task-template schema from Markdown files so every ingestion
surface (Markdown, Codex output, UI forms, notebooks) normalizes to the same
canonical projection.

Deliverables

- Implement input-dialect adapters that parse headings, bullet patterns, and
  fenced sections into the canonical schema.
- Build a normalization layer that applies stable ordering, whitespace cleanup,
  and heading canonicalization.
- Add tests that confirm templates from multiple surfaces (e.g., Markdown +
  programmatic payload) result in identical projections.

Exit Criteria The registry accepts template objects from at least two different
surfaces and the outputs are identical.

Progress

- Defined the Task Shape grammar in `schema/task_shape.yaml`, giving adapters
  clear required/optional sections, canonical names, and ordering rules to
  normalize against before feeding into any projection.
- Extended `rhizome.task_templates`, the catalog CLI, and the TUI to consume the
  grammar-normalized sections so Markdown inputs already produce the canonical
  projection expected from other surfaces.
