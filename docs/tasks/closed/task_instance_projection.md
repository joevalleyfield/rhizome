# Task Instance Projection

## Summary

- Drafted `schema/task_instance.yaml` to link instances to template identities
  and reuse Task Shape sections with deterministic metadata.
- Implemented `rhizome.task_instances` loaders and tests that enforce canonical
  template summaries and deterministic discovery of instance YAML.
- Built `rhizome.task_instance_generator` and CLI guard so every template can
  emit a placeholder TaskInstance with summary, metadata, and deterministic IDs.
- Added `rhizome.task_instance_projection` plus regression tests to rehydrate
  instances into canonical mappings (including template summaries, sections, and
  metadata) for downstream graph consumers.

## Outcome

- Real and generated tasks now surface as structured TaskInstance records tied
  to template identities, with deterministic projections validated by tests.
