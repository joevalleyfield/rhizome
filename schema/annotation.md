# Annotation Contract v0.1 (Draft)

This document defines Rhizome's universal annotation contract: how annotations
are identified, addressed, ordered, projected, and mutated through the event
log. Annotations are the extensibility layer of the Backbone Graph and replace
node-type proliferation with a stable, tool-agnostic mechanism.

---

## 1. Purpose and Scope

- Provide deterministic rules for attaching annotations to nodes and events.
- Define addressing and stable identity so reprojection and replay preserve
  ordering and attachment.
- Specify minimal mutation vocabulary for reducers and tools.
- Establish projection-facing hints to keep annotations stable across source
  transformations.

This contract underpins notebook semantics, viewer surfaces, and federated
execution domains.

Annotations are non-authoritative metadata. They may record provenance,
observations, metrics, and narrative, but they may not be the sole carrier of
information required for replay.

---

## 2. Annotation Envelope

Annotations are represented as `type: annotation` nodes that follow the
canonical node envelope (see `schema/node.md`) plus the annotation-specific
fields below.

Top-level keys (canonical order):

```yaml
type: annotation
id: <uuid-v4-string>
name: <string?>

semantic:
  inputs: [] # unused for annotations
  outputs: [] # unused for annotations
  edges: <AnnotationEdge[]>

body:
  format: markdown | text | json | <other>
  content: |
    <annotation content>

meta:
  role: <string?> # e.g. comment, review, hint, projection
  state: <string?> # e.g. draft, published, resolved
  thread: <string?> # thread identifier for grouping
  projection_hints: <ProjectionHints?>
  order: <OrderKey?>
  lineage: <LineageRef?>
  tags: <string[]>
  created: <timestamp>
  modified: <timestamp>
```

### 2.1 `semantic.edges` for attachments

Annotations attach via edges of `kind: annotation`:

```yaml
semantic:
  edges:
    - kind: annotation
      to: <uuid-v4-string> # target node or event id
      role: <string?> # optional attachment role (e.g. on_input, on_output)
      path: <string?> # optional projection path (e.g. cell:3/output)
```

Reducers MUST treat `kind: annotation` edges as non-semantic; they do not
participate in the semantic DAG constraint.

### 2.2 `meta.projection_hints`

Projection hints keep annotations stable across reprojection:

```yaml
projection_hints:
  source: <string?> # projection origin (e.g. markdown, notebook, bundle)
  path: <string?> # projection path within source
  anchor: <string?> # stable anchor within the projection (e.g. heading id)
```

These hints do not define identity directly; they provide deterministic anchors
for projection logic and viewers.

### 2.3 `meta.order`

Order keys maintain deterministic ordering for annotations attached to the same
target:

```yaml
order:
  position: <integer?> # explicit ordering value
  key: <string?> # optional derived stable key (e.g. anchor + local index)
```

Reducers SHOULD sort annotations first by `position` when present, otherwise by
`key`, then by `id` as a final tiebreaker. Reprojection SHOULD preserve order
keys when source ordering is unchanged.

### 2.4 `meta.lineage`

Lineage references allow annotations to evolve without losing history:

```yaml
lineage:
  parent: <uuid-v4-string?> # prior annotation id
  thread: <string?> # shared with `meta.thread` when logical
```

Reducers MUST NOT infer lineage; it is advisory metadata. Tools SHOULD preserve
`parent` when emitting updates that supersede a prior annotation.

---

## 3. Addressing and Identity

- **Identifier:** `id` MUST be a UUID (v4 recommended) and remains stable for
  the lifetime of the annotation.
- **Attachment address:** defined by the `annotation` edge target plus optional
  `path` and `role`. This allows multiple annotations on the same node to remain
  distinguishable.
- **Projection anchoring:** `projection_hints.path` and
  `projection_hints.anchor` provide deterministic remapping between source
  positions and graph attachments.

Identity stability rules:

- Reprojecting unchanged source MUST NOT change annotation IDs or order keys.
- When source moves but anchor/path remain resolvable, the existing annotation
  should reattach rather than create a new one.
- If anchors become ambiguous, reducers MAY fall back to ordering rules and `id`
  to retain determinism.

---

## 4. Mutation Vocabulary (Event-Level)

Annotation mutations flow through the event log (see `schema/event.md`):

- `annotation_created` — introduces a new annotation node and attachment edges.
- `annotation_updated` — replaces the annotation node (including order/role).
- `annotation_deleted` — removes the annotation node and its annotation edges.
- `annotation_reordered` — optional lightweight event to update `meta.order`
  without touching content.

Reducers MUST treat these as the canonical source of annotation state and
ordering, derived from events.

### 4.1 Projection metadata on attachment edges

When a projection emits annotation edges (for example, Markdown headings → graph
sections), the edge payload MAY include a `projection` mapping to preserve
source context:

```yaml
edge:
  id: <string>
  type: annotation
  from: <annotation-id>
  to: <target-id>
  role: <string?>
  projection:
    source: <string?> # e.g. markdown
    path: <string?> # projection path for the source
    anchor: <string?> # source-local anchor (heading text/slug)
    slug: <string?> # optional slug used during projection
    uuid: <string?> # optional projection-uuid when available
```

Reducers SHOULD preserve this projection metadata on edges and in snapshots so
that viewers and identity-resolution layers can debug and reconcile projections
without guessing.

---

## 5. Reducer Expectations

Reducers MUST:

- apply annotation events deterministically in log order;
- enforce that `annotation` edges do not violate the semantic DAG;
- maintain ordering using `meta.order` rules with `id` as a tiebreaker;
- allow annotations to target both nodes and events (when event-addressing is
  enabled by the event schema);
- preserve projection hints during replay; reprojection logic MAY update
  `projection_hints` when anchors change but MUST keep IDs stable when possible.

---

## 6. Forward Compatibility

Future versions may:

- add richer projection anchors (e.g. byte ranges, AST paths);
- standardize on path schemas per projection type;
- add annotation-level policies (visibility, ACLs);
- extend lineage to multi-parent merges.

Current rules remain minimal to unblock reducers, viewers, and notebook
integration while keeping replay deterministic.\*\*
