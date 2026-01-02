# Source-Tree Projection (Universal Carrier Surface)

The source-tree projection treats a workspace directory of node files as the
universal carrier surface for the workspace. "Universal" means every node type
must be representable in the source-tree materialization (see
`docs/design/completeness_model.md` and `docs/design/semantic_assumptions.md`,
A1-A5). "Authoritative" here means globally complete and intent-bearing. Each
node is represented by paired files—metadata plus content—with stable projection
identity so changes on disk translate into deterministic events and replayable
graph state.

The source-tree is the editing authority for the complete projection; canonical
serialization is internal storage and may lag behind the surface. Drift is
allowed only when bounded and observable.

Placement policy: this document concerns the source-tree surface only. Canonical
serialization artifacts remain internal and non-authoritative for editing
affordances. The default source-tree surface is user-visible under `nodes/` at
the workspace root; an internal carrier mode under `.rhizome/` is exceptional
(debug/transport) and must be explicitly configured.

Explicitly forbidden: no node may exist only in a non-persistent projection. See
`docs/design/source_tree_serialization_contract.md` for the serialization limits
and explicit non-representability expectations. The source-tree may materialize
canonical node files, but it does not define identity; canonical bytes remain
authoritative.

## Identity and Anchors

- **Origin:** `source_tree`
- **Anchor tuple:** `(origin, path, anchor)` where `path` is the POSIX,
  workspace-relative path to the metadata file (including extension) and
  `anchor` is the shared file stem. Example:
  `nodes/research/hypothesis.meta.yaml` →
  `(source_tree, nodes/research/hypothesis.meta.yaml, hypothesis)`. Content
  files share the anchor but do not carry projection hints.
- **Naming:** paths and anchors should be human-meaningful and deterministic;
  UUIDs are a last resort when no stable human label exists. This naming
  expectation applies across all node types represented in the source-tree
  surface.
- **UUIDs:** `id` and `meta.projection_hints.uuid` default to
  `anchor_uuid("source_tree", path, anchor)`; when a UUID is already present
  (e.g., porcelain rename/move), the planner preserves it while refreshing
  `path`/`anchor`/`slug` so identity stays stable across reprojection.
- **Tags:** nodes MAY include `projection:source_tree` (in addition to type or
  domain tags) to signal source-tree-native editing semantics and origin. This
  tag does not scope representation; the source-tree must represent all node
  types regardless of tag.
- **Ordering:** default deterministic ordering is lexical by `(path, anchor)`;
  `meta.order.position` / `meta.order.key` MAY override per-node ordering for
  projections that need stable sibling sequences.

## Node Files (paired metadata + content)

- Each node owns one machine-written metadata file `*.meta.yaml` plus one or
  more human-editable content files (`*.content.md`, `.py`, `.ipynb`, etc.), all
  under the configured nodes directory. This pairing applies to all represented
  nodes, not only those tagged `projection:source_tree`. Metadata decorates
  payloads; it does not obscure them.
- Node kind is preserved: non-annotation nodes MUST NOT be retyped as
  annotations for fallback or materialization.
- Legacy single-file `*.yaml` nodes are unsupported; the projection refuses when
  such files are present.
- Projection hints live **only** in the metadata file:

  ```yaml
  meta:
    projection_hints:
      source: source_tree
      path: nodes/research/hypothesis.meta.yaml # workspace-relative
      anchor: hypothesis # file stem
      uuid: <anchor_uuid(...)> # MUST match node.id
  ```

- `meta.created` / `meta.modified` are updated on emission to mirror the event
  envelope timestamps but are not used for identity.
- Content files carry no projection hints and no schema requirements; body
  formats persist as written.
- When a payload has a natural native form (text, image, binary, etc.), it is
  materialized in that form so opening the file in a native tool works without
  Rhizome-specific extraction.
- External artifacts referenced by Definitions are semantic dependencies; if a
  referenced resource is missing, replay fails even if execution could have
  proceeded with runtime state.

## Lossless Responsibilities by Node Kind

The source-tree must serialize the following losslessly for each node kind. The
lists below enumerate the mandatory fields; any additional metadata may be
present but cannot override these requirements.

### Definition Nodes

- `id`, `type`, and `name` (if present).
- `semantic` ports and `semantic.edges` (relationships remain explicit).
- `body.format` and `body.content` when represented natively.
- `meta.tags` and `meta.projection_hints` (identity and origin stability).

### Instance Nodes

- `id`, `type`, and `name` (if present).
- `semantic` ports and `semantic.edges` (call-site structure).
- `meta.tags` and `meta.projection_hints`.

### Annotation Nodes

- `id`, `type`, and `name` (if present).
- `semantic.edges` for annotation linkage where applicable.
- `meta.tags`, `meta.role`, and `meta.thread` (annotation context).
- `meta.projection_hints`.

## Explicit Prohibitions

- Filenames and directory structure are navigational affordances only.
- Annotation bodies do not carry payload semantics.
- The source-tree must not tunnel meaning through file paths or annotations to
  compensate for missing representation.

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
  - `node_created` when a metadata file plus required content appears (after
    validation via `rhizome.nodes` loader).
  - `node_updated` when metadata changes or when any associated content file
    changes the node body.
  - `node_deleted` when the metadata file disappears, expressing deletion intent
    via absence; content files without metadata emit diagnostics (no node
    creation).
  - Structural `edge_created` / `edge_deleted` for the derived section/next
    edges after node mutations so reducer ordering constraints stay satisfied.
- Emission order is deterministic: create/update nodes → structural edges →
  deletes. Deletes for nodes precede deletes for edges that point to them.
- Round-trip: `filesystem → events → reducer → snapshot → exporter` rebuilds the
  same paired files (metadata with projection hints, content as written) modulo
  whitespace formatting; re-running the projection after replay MUST be a no-op.
  This applies to the universal source-tree surface, not a projection-scoped
  subset.

## Jurisdiction Boundaries

- The projection only operates within a workspace root (`.rhizome/` or legacy
  `.rhizome-root`); plan/apply refuse when outside jurisdiction.
- Nodes and log paths must share the same workspace root; cross-root operations
  are refused.

## Porcelain Integration

- `--nodes-dir` defaults to `nodes/`; nested directories are allowed and are
  preserved in projection metadata.
- Porcelain commands and watchers route by file role: metadata writes maintain
  projection hints and identity; content writes update bodies without touching
  projection hints.
- Bundle acceptance and other projections MAY co-exist; when both a bundle and
  source-tree version of a node exist, the projection UUID governs resolution.
