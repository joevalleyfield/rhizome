# Workspace Root Canonical Examples

- Category: Policy / Examples
- Enables: `docs/tasks/open/workspace_jurisdiction_realization.md`

## Motivation

Examples make the workspace jurisdiction boundary concrete without adding new
semantics. They give future tooling a shared set of layouts and expected
behavior to validate against.

## Goal

Provide small, canonical directory layouts that illustrate workspace root
jurisdiction edge cases and the required tool behavior at each boundary.

## Deliverables

- Example layouts covering:
  - Single workspace root with descendants.
  - No workspace root present.
  - Nested workspace roots as hard boundaries.
  - Explicit import crossing the boundary.
- Each example ends with a one-line required tool behavior statement.
- Examples avoid CLI flags, config schemas, or implementation detail.

## Examples

Example A: Single root with descendants

```text
project/
  [workspace-root]
  docs/
    notes.md
  src/
    module.py
```

Required behavior: tools may treat `project/` descendants as under Rhizome
control and must refuse to claim canonical meaning for paths outside `project/`.

Example B: No workspace root present

```text
scratch/
  notes.md
  src/
    module.py
```

Required behavior: tools that emit events or claim canonical meaning must refuse
to operate anywhere in `scratch/`.

Example C: Nested workspace roots

```text
workspace/
  [workspace-root]
  docs/
    notes.md
  subspace/
    [workspace-root]
    data/
      inputs.csv
```

Required behavior: the active jurisdiction for `subspace/` is the nested root;
crossing from `workspace/` into `subspace/` (or back) is a boundary crossing
that requires explicit import provenance.

Example D: Explicit import crossing

```text
workspace/
  [workspace-root]
  data/
    local.csv
external/
  dataset.csv
```

Required behavior: `external/dataset.csv` remains outside jurisdiction until an
explicit import records provenance for the boundary crossing.

## Exit Criteria

- A reader can infer boundary behavior from the examples alone.
- Examples introduce zero new semantics beyond `schema/workspace-root.md`.

## Outcome

- Added canonical layouts to `docs/examples/workspace_root_layouts.md`.
