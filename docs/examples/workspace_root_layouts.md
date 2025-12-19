# Workspace Root Canonical Layouts

These layouts illustrate workspace jurisdiction boundaries and required tool
behavior. They do not prescribe CLI, configuration, or implementation detail.

## Example A: Single root with descendants

```text
project/
  [workspace-root]
  docs/
    notes.md
  src/
    module.py
```

Required behavior: descendants of `project/` may be treated as under Rhizome
control; paths outside `project/` must not be treated as canonical.

## Example B: No workspace root present

```text
scratch/
  notes.md
  src/
    module.py
```

Required behavior: tools that emit events or claim canonical meaning must refuse
to operate anywhere under `scratch/`.

## Example C: Nested workspace roots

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
crossing between the two roots requires explicit import provenance.

## Example D: Explicit import crossing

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
