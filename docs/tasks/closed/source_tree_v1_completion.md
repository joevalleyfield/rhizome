# Source-Tree v1 Completion

- Category: planning / arc
- Purpose: Complete and harden the source-tree projection as the canonical
  projection.
- Intent: Finalize layout, serialization, identity, and recompute invariants for
  canonical source-tree v1.
- Scope: Canonical projection only; no other projections or lenses.

## Goal

Stand up the full source-tree v1 that satisfies canonical authority (layout,
serialization, identity, recompute invariants) without expanding into other
projections.

## Canonical Invariants (declarative, checkable)

- Layout: Each node lives as paired files under the workspace (configurable
  `--nodes-dir`): one metadata file `*.meta.yaml` (machine-owned, bijective) and
  one or more content files (`*.content.md`, `.py`, `.ipynb`, etc.) that are
  schema-free and human-editable. Directories provide containment only; no
  payload in directories.
- Serialization: Projection hints (`source`, POSIX workspace-relative `path`,
  `anchor`, `uuid`) live only in the metadata file and reflect the node’s
  location/anchor; content files never embed projection hints; metadata writes
  are stable modulo whitespace.
- Identity: `node.id` equals `meta.projection_hints.uuid` in metadata and is
  reconstructible from `(source_tree, path, anchor)` in the metadata file alone;
  content files carry no identity material.
- Recompute: Watcher/planner routes edits by file role (metadata vs content);
  unchanged trees are no-ops; deterministic emission ordering remains
  create/update → structural edges → deletes; porcelain applies with provenance
  stamps; replay/export round-trips preserve paired layout without migration.

## Deliverables

- Canonical source-tree v1 obligation tracked; implementation tasks to be filed
  separately.

## Exit Criteria

- Source-tree v1 is complete/hardened for canonical use; this arc closes.

## Outcome

- Paired metadata/content layout enforced across porcelain, bundle, watcher, and
  schema documents; projection hints now live only in metadata files.
- Identity/recompute invariants validated: watcher routing split by file role,
  deterministic emission ordering preserved, round-trip export/import produces
  paired files, and append gate sentinel guards porcelain admission.
- No migration required beyond paired layout adoption; existing tests updated to
  cover paired files and watcher behavior.

## Threading (registry and graph fields)

- file_id: source_tree_v1_completion
- human_title: Source-Tree v1 Completion
- origin: docs/tasks/open/source_tree_projection_canonicalization.md
- path: docs/tasks/closed/source_tree_v1_completion.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: canonical_source_tree_v1
- state: closed
