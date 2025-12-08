# Task Dependency Edges

## Summary

- Promoted template dependency metadata into typed BackboneGraph edges
  (`depends_on`, `enables`, `implements`, `instantiates`) and codified their
  constraints in `schema/task_template.yaml`.
- Updated the projection to emit deterministic edges linking templates through
  these types so navigation surfaces can traverse real relationships instead of
  implicit lists.
- Added regression coverage to keep the semantic DAG stable and reproducible.

## Outcome

- Template nodes now appear in the semantic dependency DAG with typed edges,
  enabling downstream graph navigation and consistency checks.
