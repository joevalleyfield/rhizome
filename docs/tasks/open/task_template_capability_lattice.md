# Task Template Capability Lattice

Category: Knowledge Navigation / Capability System Depends on:
task_dependency_edges.md Enables: recommendation, coverage analysis, capability
graph

Goal Elevate templates to capability-introducing patterns by treating the
`Enables` section as declarations of new capability nodes, setting the stage for
recommendation and coverage reasoning.

Deliverables

- Define a capability node schema that captures what each template unlocks.
- Create a mapping projection that links templates to the capability nodes they
  introduce.
- Add tests that validate lattice consistency for a representative set of
  templates and capabilities.

Exit Criteria Capabilities surface as nodes connected to templates in the
lattice and can be used for coverage/recommendation reasoning.

Progress

- Drafted `schema/capability.yaml` so capability nodes have deterministic
  identifiers, descriptions, and template back-links that can plug into the
  lattice projection.
