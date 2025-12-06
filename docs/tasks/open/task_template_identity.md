# Task Template Identity

Category: Identity Layer Depends on: task-template-projection.md Enables:
cross-surface task references, template upgrades

Goal Introduce the identity triple for templates (`file_id`, `human_title`,
optional `stable_uuid`) and ensure downstream projections consume it
consistently so the ontology can grow beyond Markdown alone.

Deliverables

- Define a `TemplateIdentity` schema that records the path, display title, and
  reserved UUID slot.
- Update the template projection to emit the normalized identity triple with
  each record.
- Add tests that assert filename/title preservation and ensure the identity
  structure survives normalization.

Exit Criteria All template records include a normalized identity structure and
can be resolved using the expanded triple.

Progress

- Embedded the identity triple directly in `schema/task_template.yaml`, so
  projections already output `file_id`, `human_title`, and the reserved
  `stable_uuid` slot as part of each template record.
