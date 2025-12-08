# Task Template Capability Lattice

## Summary

- Defined the capability node schema (`schema/capability.yaml`) and used it to
  materialize capability nodes from template `Enables` sections with stable IDs
  and template back-links.
- Added a capability lattice projection (`rhizome.capability_lattice`) that
  emits capability and template nodes plus typed edges (`enables`, `depends_on`)
  for downstream coverage/recommendation surfaces.
- Added CLI support (`rhizome.tools.capabilities`) to export the lattice
  artifact alongside other projections.
- Added regression tests to verify deterministic capability nodes,
  de-duplication, and edge typing across multiple templates.

## Outcome

- Capabilities now surface as first-class nodes connected to their introducing
  templates, enabling coverage analysis and recommendation reasoning on a
  deterministic lattice artifact.
