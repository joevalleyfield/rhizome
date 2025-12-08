# Task Template Schema Second Pass

Category: Docs / Schema Depends on: task_template.yaml, task_graph.yaml Enables:
cleaner template authoring guides, deterministic projections

Goal Re-examine the task_template schema structure (sections vs attributes,
required fields, ordering) and adjust as needed. Update emitters/consumers
(catalog, graph projection, reducers/viewers) to match the revised schema,
keeping deterministic outputs and minimizing author friction.

Deliverables

- Schema review with proposed changes (e.g., treat Category as an attribute vs
  section; clarify required/optional fields; ordering rules; progress
  representation).
- Updated `schema/task_template.yaml` (and related schemas if needed) reflecting
  the revised structure and examples.
- Projection/catalog emitters updated to emit the new shape; consumers (task
  graph snapshot, viewers, tests) aligned.
- Migration notes: how to adapt existing templates, and any tooling to normalize
  current docs.
- Tests: refreshed fixtures and schema/projection tests covering the new
  contract.

Exit Criteria Schema changes are documented and merged, emitters/consumers/tests
are green under the new contract, and authoring docs reflect the revised
structure.

Progress

- Identified tension: `Category` is currently a required section; reconsider
  promoting it to an attribute and simplifying required sections.
