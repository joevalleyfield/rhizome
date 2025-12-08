# Task Template Identity

## Summary

- Embedded the identity triple (`file_id`, `human_title`, reserved
  `stable_uuid`) directly into `schema/task_template.yaml` to normalize template
  references.
- Updated the template projection to emit the identity structure alongside
  normalized sections so downstream consumers resolve templates consistently.
- Added tests to assert filename/title preservation and durability of the
  identity structure through normalization.

## Outcome

- All template records now carry a normalized identity triple, enabling
  consistent cross-surface references and future stable UUID upgrades.
