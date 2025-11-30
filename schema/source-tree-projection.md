# Source-Tree Projection (Authoritative Surface)

The source-tree projection treats a workspace directory of node files as the
authoritative editing surface. Each file maps bijectively to a node with stable
projection identity so changes on disk translate into deterministic events and
replayable graph state.

## Identity and Anchors

- **Origin:** `source_tree`
- **Anchor tuple:** `(origin, path, anchor)` where `path` is the POSIX,
  workspace-relative path to the node file (including extension) and `anchor`
  is the file stem. Example: `nodes/research/hypothesis.yaml` →
  `(source_tree, nodes/research/hypothesis.yaml, hypothesis)`.
- **UUIDs:** `id` and `meta.projection_hints.uuid` default to
  `anchor_uuid("source_tree", path, anchor)`; when a UUID is already present
  (e.g., porcelain rename/move), the planner preserves it while refreshing
  `path`/`anchor`/`slug` so identity stays stable across reprojection.
- **Tags:** nodes MUST include `projection:source_tree` (in addition to type or
  domain tags) so porcelain and viewers can filter by origin.
- **Ordering:** default deterministic ordering is lexical by `(path, anchor)`;
  `meta.order.position` / `meta.order.key` MAY override per-node ordering for
  projections that need stable sibling sequences.

## Node Files (authoritative payload)

- One YAML file per node; schema follows `schema/node.md`.
- Required projection hints:

  ```yaml
  meta:
    projection_hints:
      source: source_tree
      path: nodes/research/hypothesis.yaml   # workspace-relative
      anchor: hypothesis                     # file stem
      uuid: <anchor_uuid(...)>               # MUST match node.id
  ```

- `meta.created` / `meta.modified` are updated on emission to mirror the event
  envelope timestamps but are not used for identity.
- `body.format` defaults to `markdown` unless explicitly set; other formats
  (python, text, mermaid, etc.) are allowed and round-trip unchanged.

## Structural Edges

- The projection reconstructs deterministic **annotation** edges to mirror the
  filesystem tree without relying on traversal side effects:
  - **section** edges link directory container → file nodes using the directory
    path as the anchor UUID seed. The root container is derived from the
    workspace root (`path = "."`, `anchor = "root"`).
  - **next** edges order siblings within a directory by `meta.order` (when
    present) otherwise lexical `(path, anchor)`.
- Existing **semantic** or additional **annotation** edges declared in events
  are preserved; the source-tree projection MUST NOT invent or discard those.
- All emitted edges carry `projection` metadata mirroring the anchor tuple of
  the source node so reducer invariants can enforce provenance.

## Event Emission and Round-Trip

- Reprojecting an unchanged tree MUST emit no events.
- File-level diffs emit:
  - `node_created` for new files (after validation via `rhizome.nodes` loader).
  - `node_updated` when the canonical mapping of a file changes (body, semantic
    section, metadata other than timestamps).
  - `node_deleted` when a file disappears.
  - Structural `edge_created` / `edge_deleted` for the derived section/next
    edges after node mutations so reducer ordering constraints stay satisfied.
- Emission order is deterministic: create/update nodes → structural edges →
  deletes. Deletes for nodes precede deletes for edges that point to them.
- Round-trip: `filesystem → events → reducer → snapshot → exporter` rebuilds
  the same node files (including projection hints and ordering keys) modulo
  whitespace formatting; re-running the projection after replay MUST be a
  no-op.

## Porcelain Integration

- `--nodes-dir` defaults to `nodes/`; nested directories are allowed and are
  preserved in projection metadata.
- Porcelain commands that write node files (new/edit/rename/delete) MUST
  populate/maintain the `source_tree` projection hints so identity survives
  moves and merges.
- Bundle acceptance and other projections MAY co-exist; when both a bundle and
  source-tree version of a node exist, the projection UUID governs resolution.
