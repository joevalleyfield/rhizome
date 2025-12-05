# Task Dependency Edges

Category: Backbone Graph / Semantic Edges Depends on: task_template_identity.md
Enables: task graph projection, navigation UI

Goal Represent template dependencies as typed edges in the BackboneGraph (e.g.,
`depends_on`, `enables`, future `implements`, `instantiates`) instead of passive
metadata, so task templates contribute to navigation intelligence.

Deliverables

- Define edge-type schemas that describe constraints (`depends_on`) and
  capability introductions (`enables`).
- Update the projection to emit deterministic edges linking templates through
  the new edge types.
- Add tests that verify the edge output, ensure determinism, and confirm the
  resulting semantic DAG structure.

Exit Criteria Templates appear as nodes connected by typed edges in the semantic
dependency DAG.

Progress

- Captured dependency targets and typed edges within
  `schema/task_template.yaml`, ensuring the projection now emits deterministic
  records for `depends_on`, `enables`, `implements`, and `instantiates`
  relationships.
