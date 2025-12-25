# Event Schema v0

This document specifies the canonical representation of **Events** in Rhizome
for Schema v0. Events are the sole way to mutate canonical graph state: they are
appended to an ordered, hash-chained log and replayed to derive the Backbone
Graph.

The design goal is:

- deterministic replay across implementations, and
- a minimal set of event types that can express node, edge, and policy changes
  without embedding business logic in the event format itself.

---

## 1. Event Envelope

Every event in the log conforms to a common envelope. Events MAY be stored as
newline-delimited JSON (`.jsonl`) or YAML documents; fields and semantics are
identical.

```yaml
id: <uuid-v4-string>
ts: <timestamp> # event timestamp

type: <EventType> # logical event type
actor: <string?> # human or agent identifier
context: <ContextRef?> # optional bundle/session reference
metadata: <EventMetadata?> # projection + execution metadata

prev: <hex-string?> # hash of previous event in log
hash: <hex-string?> # hash of this event (envelope + payload)

payload: <EventPayload> # type-specific body
```

Canonical key order is:

```text
id
ts
type
actor
context
metadata
prev
hash
payload
```

### 1.1 `id`

- REQUIRED.
- Globally unique identifier for this event (UUID v4, lowercase string).

### 1.2 `ts`

- REQUIRED.
- ISO 8601 timestamp in UTC indicating when the event was created.

### 1.3 `type`

- REQUIRED.
- Enumerated logical type; see Section 2.

### 1.4 `actor`

- OPTIONAL.
- String identifier for the human, process, or agent that emitted the event.

### 1.5 `context`

- OPTIONAL.
- Reference to a higher-level bundle, session, or notebook cell execution (exact
  structure is intentionally loose in v0 and MAY be just a string).

### 1.6 `prev` and `hash`

Hash fields support a simple hash-chained log.

- `prev` – OPTIONAL for the first event in a log, REQUIRED otherwise. Contains
  the hex-encoded hash of the previous event.
- `hash` – REQUIRED. Hex-encoded digest of this event's canonical serialization
  (envelope + payload), using an implementation-defined algorithm (SHA-256
  RECOMMENDED).

Validators MAY recompute `hash` and `prev` to ensure log integrity.

### 1.7 `payload`

- REQUIRED.
- An object whose shape depends on `type`.

### 1.8 `metadata`

Structured context for projection, execution, and provenance:

```yaml
metadata:
  projection:
    origin: <string?> # e.g. markdown, notebook, bundle
    path: <string?> # path within projection source
    anchor: <string?> # stable anchor identifier within projection
  domain: <string?> # execution domain (e.g. python-kernel, shell)
  continuation: <string?> # continuation/session token
  provenance: <string?> # free-form origin or tool id
  intent: <string?> # optional semantic intent label
  extensions: <object?> # implementation-specific metadata
```

Reducers MAY use `metadata.projection` to maintain identity stability during
reprojection. Unknown fields in `extensions` MUST NOT break replay.

---

## 2. Event Types

Schema v0 defines a small set of core event types. Implementations MAY support
additional experimental types, but reducers MUST ignore unknown types rather
than failing replay.

```text
node_created
node_updated
node_deleted

edge_created
edge_deleted

meta_attached
meta_detached

annotation_created
annotation_updated
annotation_deleted
annotation_reordered

cell_created
cell_updated
cell_deleted
cell_executed

prompt_captured
response_captured

diagnostic_created

# Projection/chunk events (schema drafts in chunk_reason.md)
chunk_created
chunk_replaced
```

Additional policy or bundle-level event types MAY be added in later schema
versions.

### 2.1 `node_created`

Introduces a new node into the Backbone Graph.

```yaml
type: node_created
payload:
  node: <Node>
```

- `node` – REQUIRED. Complete node document conforming to `schema/node.md`.
- Reducers MUST fail if `node.id` already exists.

### 2.2 `node_updated`

Changes an existing node. Schema v0 models updates as whole-node replacement.

```yaml
type: node_updated
payload:
  prior_id: <uuid-v4-string> # id of node being updated
  node: <Node> # full replacement node
```

- `prior_id` – REQUIRED. Must match the `id` of the node to be updated.
- `node` – REQUIRED. Full replacement node; `node.id` MUST equal `prior_id`.

Reducers MAY implement this as "latest-write wins" while keeping previous
materializations for auditing.

### 2.3 `node_deleted`

Logically removes a node from active graph state.

```yaml
type: node_deleted
payload:
  id: <uuid-v4-string>
```

- `id` – REQUIRED. Identifier of the node to remove.
- Reducers MAY choose ablation strategies (e.g. tombstone vs. hard delete) but
  MUST ensure that subsequent replay yields consistent state.

### 2.4 `edge_created`

Adds an edge to the graph.

```yaml
type: edge_created
payload:
  edge: <Edge>
```

- `edge` – REQUIRED. Edge record conforming to `schema/edge.md`.
- Reducers MUST enforce the semantic DAG constraint for `type: semantic` edges
  and MUST ensure `from` and `to` reference existing nodes.

### 2.5 `edge_deleted`

Removes an edge from the graph.

```yaml
type: edge_deleted
payload:
  id: <uuid-v4-string>
```

- `id` – REQUIRED. Identifier of the edge to remove.

### 2.6 `meta_attached`

Associates additional metadata with an existing node or edge without changing
its core semantics.

```yaml
type: meta_attached
payload:
  target_type: node | edge
  target_id: <uuid-v4-string>
  meta: <object>
```

- `target_type` – REQUIRED. Either `node` or `edge`.
- `target_id` – REQUIRED. Target node or edge identifier.
- `meta` – REQUIRED. Arbitrary metadata object; reducers MAY merge this into
  existing `meta` sections.

### 2.7 `meta_detached`

Removes or prunes previously attached metadata.

```yaml
type: meta_detached
payload:
  target_type: node | edge
  target_id: <uuid-v4-string>
  keys: <string[]?>
```

- `keys` – OPTIONAL. If provided, indicates which metadata keys to remove. If
  omitted, reducers MAY clear all auxiliary metadata for the target.

### 2.8 `annotation_created`

Introduces a new annotation node and its attachment edges.

```yaml
type: annotation_created
payload:
  annotation: <Node> # MUST be type: annotation
```

- `annotation` – REQUIRED. Complete annotation node conforming to
  `schema/annotation.md`.
- Reducers MUST fail if `annotation.id` already exists.

### 2.9 Cell events

Notebook cell events mirror the schema in `schema/cell_event.md` and let
reducers project notebook surfaces into the Backbone Graph while preserving
ordering and execution history.

```text
cell_created   # create a notebook cell
cell_updated   # replace cell contents/metadata
cell_deleted   # remove a cell
cell_executed  # append immutable execution outputs
```

Reducers MAY project these into `annotation` nodes (via `node_*` mutations) and
SHOULD preserve execution history appended by `cell_executed`.

### 2.10 `annotation_updated`

Replaces an existing annotation node (content, metadata, ordering).

```yaml
type: annotation_updated
payload:
  prior_id: <uuid-v4-string>
  annotation: <Node> # full replacement; id must match prior_id
```

- `prior_id` – REQUIRED. Identifier of the annotation being replaced.
- `annotation` – REQUIRED. Full replacement annotation node; `id` MUST match
  `prior_id`.

### 2.11 `annotation_deleted`

Removes an annotation and its annotation edges.

```yaml
type: annotation_deleted
payload:
  id: <uuid-v4-string>
```

- `id` – REQUIRED. Identifier of the annotation to delete.

### 2.12 `annotation_reordered`

Lightweight update to adjust ordering without changing annotation content.

```yaml
type: annotation_reordered
payload:
  id: <uuid-v4-string>
  order:
    position: <integer?>
    key: <string?>
```

- Reducers SHOULD update only ordering metadata and leave content untouched.

### 2.13 `chunk_created` / `chunk_replaced` (draft)

Projection chunk events (see `schema/chunk_reason.md`) capture spans plus
derivation evidence and semantic roles. Span is an attribute; identity is
content + projection origin. Overlap is permitted when `semantic_role` differs;
containment/overlap relationships should be explicit in projection metadata.

```yaml
type: chunk_created
payload:
  doc_identity: sample_task_doc.md
  projection_origin: markdown
  chunk:
    chunk_id: <uuid>
    start: 0
    end: 42
    text: "Title\n\nBody..."
    semantic_role:
      kind: section
      level: 1
      label: Title
      scope: markdown
    reasons:
      - reason_kind: symbol
        source: lsp
        rule_id: Section
        range: { start: 0, end: 42 }
        provenance:
          tool: marksman
          version: 2024-12-01
```

`chunk_replaced` supersedes prior chunk_ids append-only (e.g., split/join);
reducers MUST NOT reuse chunk_ids for divergent spans.

`chunk_replaced` lineage example (split → join):

`````yaml
- type: chunk_replaced
  payload:
    doc_identity: sample_task_doc.md
    projection_origin: markdown
    chunk:
      chunk_id: bbb22222-2222-5222-9222-bbbbbbbbbbbb
      start: 0
      end: 12
      text: "# Sample Task\n"
      semantic_role:
        kind: section
        level: 1
        label: Sample Task
        scope: markdown

### 2.14 `prompt_captured`

Captures raw prompt text from stdin-based ingestion without interpretation.

```yaml
type: prompt_captured
payload:
  content: <string>
````markdown

- `content` – REQUIRED. Raw prompt text, captured verbatim.

### 2.15 `response_captured`

Captures raw response text from stdin-based ingestion without interpretation.

```yaml
type: response_captured
payload:
  content: <string>
```

- `content` – REQUIRED. Raw response text, captured verbatim. reasons: -
  reason_kind: split source: projection rule_id: heading range: { start: 0, end:
  12 } provenance: { tool: rhizome, version: draft } replaces: -
  aaa11111-1111-5111-9111-aaaaaaaaaaaa
- type: chunk_replaced payload: doc_identity: sample_task_doc.md
  projection_origin: markdown chunk: chunk_id:
  ccc33333-3333-5333-9333-cccccccccccc start: 12 end: 42 text: "Body text
  here.\n" semantic_role: kind: body scope: markdown reasons: - reason_kind:
  split source: projection rule_id: body range: { start: 12, end: 42 }
  provenance: { tool: rhizome, version: draft } replaces: -
  aaa11111-1111-5111-9111-aaaaaaaaaaaa
- type: chunk_replaced payload: doc_identity: sample_task_doc.md
  projection_origin: markdown chunk: chunk_id:
  ddd44444-4444-5444-9444-dddddddddddd start: 0 end: 42 text: "# Sample
  Task\n\nBody text here.\n" semantic_role: kind: section level: 1 label: Sample
  Task (edited) scope: markdown reasons: - reason_kind: join source: projection
  rule_id: section range: { start: 0, end: 42 } provenance: { tool: rhizome,
  version: draft } replaces: - bbb22222-2222-5222-9222-bbbbbbbbbbbb -
  ccc33333-3333-5333-9333-cccccccccccc

`````

Reducers MUST enforce:

- No `chunk_id` reuse for divergent spans or roles.
- Overlap allowed only when `semantic_role` differs; identical span + role must
  be joined or rejected. ?- `replaces` lineage preserved append-only;
  replacement rewrites supersede but do not delete history.

### 2.16 `diagnostic_created`

Records a diagnostic finding produced during projection or ingest.

```yaml
type: diagnostic_created
payload:
  projection_origin: <string>
  finding:
    rule_id: <string>
    message: <string>
    severity: info | warning | error
    path: <string?>
  location:
    workspace: <string?>
    container: <string?>
```

- `projection_origin` – REQUIRED. Origin of the projection or ingest surface.
- `finding` – REQUIRED. Diagnostic details for the finding.
- `location` – OPTIONAL. Context for surfacing the diagnostic.

## 3. Log Semantics

### 3.1 Ordering

Events are totally ordered by log position. Reducers MUST process events in log
order. Timestamps (`ts`) are advisory; they do not define ordering.

### 3.2 Idempotency

Replaying the same event log from the beginning MUST yield the same final graph
state, assuming a fixed reducer implementation.

- Implementations SHOULD treat events as immutable.
- If a duplicate `id` appears with a different payload, reducers SHOULD treat
  this as an error.

### 3.3 Hash Chaining

When `prev` and `hash` are used, validators MAY:

- recompute each event's hash over the canonical serialization of the event, and
- ensure each event's `prev` matches the previous event's `hash`.

This enables tamper-evident logs but is not required for all deployments in
Schema v0.

---

## 4. Example Event Sequence

The following JSONL fragment shows a minimal flow that creates the
`compute_velocity` node and then annotates it.

```jsonl
{"id": "b0b66747-15f9-4bc4-b0f8-0d7e9ece7f10",
 "ts": "2025-11-17T17:24:00Z",
 "type": "node_created",
 "actor": "user:tim",
 "context": "session:demo",
 "prev": null,
 "hash": "…",
 "payload": {
   "node": {
     "type": "definition",
     "id": "e63f5c4f-6ba3-4c7b-ac91-1f27f1eadd55",
     "name": "compute_velocity",
     "semantic": {
       "inputs": [
         {"name": "position", "type": "float"},
         {"name": "time", "type": "float"}
       ],
       "outputs": [
         {"name": "velocity", "type": "float"}
       ],
       "edges": []
     },
     "body": {
       "format": "python",
       "content": "def compute_velocity(position, time):\n    return position / time\n"
     },
     "meta": {
       "tags": ["physics", "demo"],
       "created": "2025-11-17T17:24:00Z",
       "modified": "2025-11-17T17:24:00Z"
     }
   }
 }}

{"id": "7f6c8e69-b14d-4d43-ae71-3f1f7c1c6e22",
 "ts": "2025-11-17T17:25:30Z",
 "type": "meta_attached",
 "actor": "user:tim",
 "context": "session:demo",
 "prev": "…",
 "hash": "…",
 "payload": {
   "target_type": "node",
   "target_id": "e63f5c4f-6ba3-4c7b-ac91-1f27f1eadd55",
   "meta": {"review_status": "draft"}
 }}
```

---

## 5. Future Work

Future schema versions are expected to:

- refine the set of event types (e.g. introduce explicit `bundle_created` or
  `policy_updated` events),
- standardize the hash algorithm and canonical serialization rules, and
- add guidance for partial-node patches as an alternative to whole-node
  replacement.

Schema v0 intentionally keeps the event vocabulary small so the first
implementations of the reasoning bus and reducers can stabilize quickly.
