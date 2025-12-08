# Task Template Surface Abstraction

## Summary

- Kept the Task Shape grammar canonical (`schema/task_shape.yaml`) and reused it
  to normalize sections and placeholders across adapters.
- Added a structured payload adapter (`parse_task_template_payload`) that
  ingests non-Markdown task objects, applies the same canonical ordering,
  whitespace cleanup, and heading normalization, and produces `TaskTemplate`
  objects identical to the Markdown parser.
- Added parity tests to prove Markdown and payload surfaces yield the same
  normalized templates, including required-section placeholders.

## Outcome

- The registry now accepts task templates from both Markdown and programmatic
  payloads with identical canonical projections, unlocking multi-surface
  authoring.
