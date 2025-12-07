# Task Instance Projection

Category: Projection Layer / Task System Depends on: task_template_identity.md,
task_shape_projection.md Enables: conformity checking, task graph, contributor
workflows

Goal Define structured `TaskInstance` records that attach real tasks to their
originating template and expose validated metadata for downstream analysis.

Deliverables

- Create `schema/task_instance.yaml` that references templates and enforces
  required metadata from the task shape grammar.
- Embed the canonical template summaries (per
  `schema/task_template_catalog.yaml`) into each task instance so downstream
  viewers can render template capabilities, dependencies, lifecycle hints, and
  anchors without reparsing the original doc.
- Implement a projection that lifts existing tasks into structured instances
  tied to template identities.
- Add tests that verify conformance enforcement and ensure instance records
  resolve back to their templates.

Exit Criteria Real tasks are represented as instances that reference templates
and satisfy the structured metadata requirements.

Progress

- Drafted `schema/task_instance.yaml` so the projection already has a
  deterministic schema linking instances to template identities and reusing the
  Task Shape sections.
- Added `rhizome.task_instances` parsing helpers plus regression tests that
  ensure instance YAML documents expose the canonical template summary block and
  can be discovered deterministically, so the projection surface already has a
  loader before wiring graph outputs.
- Built `rhizome.task_instance_generator` so every template can produce a
  TaskInstance placeholder that includes the template summary, metadata, and
  deterministic ID; the generator writes YAML visible to the graph pipeline
  before any interactive tooling wires up real tasks.
- Added an `if __name__ == "__main__"` guard to
  `rhizome.task_instance_generator` so running
  `python -m rhizome.task_instance_generator` actually emits the canonical
  template summaries that fuel downstream projections and demos.
- Built `rhizome.task_instance_projection` so the loader can rehydrate instances
  into canonical mappings (including template summaries, sections, and metadata)
  and added tests to keep the serialized projections deterministic even before
  they feed into graph consumers.
