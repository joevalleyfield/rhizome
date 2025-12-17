# Source Tree v1: Paired Meta/Content Layout

- Category: refactor / layout
- Purpose: Define and enforce the paired metadata + content file layout for the
  canonical source-tree projection.
- Intent: Lock in workspace shape (metadata vs content files), watcher routing,
  and identity guarantees without redesigning emitters.
- Scope: Source-tree filesystem layout and porcelain/watcher handling only; no
  new projections or migrations.

## Constraints / Invariants to Enforce

- Filesystem layout: every node has one `*.meta.yaml` (machine-owned) plus one
  or more content files (`*.content.*`), all under the configured nodes dir.
- Projection hints and identity live only in the metadata file; content files
  are schema-free and carry no projection hints.
- Watchers route by file role: metadata changes drive projection identity and
  structural updates; content changes surface as node body updates.
- No migration guarantees: paired layout is the authoritative shape; legacy
  single-file nodes are tolerated only where tests still cover them.

## Exit Criteria

- Paired meta/content layout enforced in source-tree v1: layout rules codified,
  watcher routing split by file role, identity reconstructible from metadata
  alone.
- No sequencing/roadmap added; single-arc enforcement only.

## Progress

- Planner now loads paired metadata + content; Behave and projection tests cover
  paired layouts alongside legacy single-file nodes.
- Porcelain CLI writes/renames against `*.meta.yaml`, indexes metadata-first,
  and emits paired metadata + content files for edits/acceptance.
- Watcher routing split enforced via path classification helpers and tests;
  paired content preserved across bundle export/rename/delete flows.

## Threading (registry and graph fields)

- file_id: source_tree_paired_meta_content_layout
- human_title: Source Tree v1: Paired Meta/Content Layout
- origin: docs/tasks/open/source_tree_v1_completion.md
- path: docs/tasks/closed/source_tree_paired_meta_content_layout.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: source_tree_paired_layout
- state: closed
