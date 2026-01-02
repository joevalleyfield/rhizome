# Notebook Projection Schema (Projection Surface)

The notebook projection defines how executable notebook files (`.ipynb`) are
converted into Rhizome events or structural nodes. It is a canonical projection
surface alongside source-tree, markdown, and conversation projections.

This document specifies:

- identity rules
- deterministic ordering requirements
- event shapes
- structural node/edge shapes
- reducer-level invariants
- required metadata
- CLI boundaries

Any notebook → Rhizome import must conform exactly to this schema.

---

## 1. Goals

- Provide a **deterministic**, **replay-safe** representation of notebook cells.
- Preserve **cell identity** across edits using universal projection UUIDs.
- Represent notebook structure in two complementary modes:
  - **Event Mode** — cell lifecycle events (`cell_created`, `cell_updated`,
    `cell_deleted`, `cell_executed`).
  - **Structural Mode** — annotation nodes with `next` semantic edges capturing
    cell order.
- Avoid inferring semantics beyond cell boundaries, metadata, and ordering.
- Ensure the reducer can replay notebook events without ambiguity.

---

## 2. Identity Rules

Notebook projection uses the universal projection identity contract.

For a given notebook `<path>` and cell index `<i>`, the projection UUID is:

```text
anchor_uuid("notebook", <absolute-path>, <i>)
```

Where:

- `<absolute-path>` is normalized via universal projection identity,
- `<i>` is the **zero-based** cell index within the notebook,
- the resulting UUID is stable across re-imports unless the input cell
  boundaries change.

Each event or node MUST include:

```yaml
projection:
  projection_type: notebook
  projection_source: <path>
  projection_order: <i>
  projection_id: <uuid>
```

Projection metadata is validated by the shared projection metadata validator.

---

## 3. Input Model

A notebook is treated as an ordered list of cells:

```text
cells: [cell0, cell1, ...]
```

Each cell has:

- `cell_type` (e.g. `"code"`, `"markdown"`)
- `source` (string or list of lines)
- `metadata` (arbitrary JSON object)
- optional `outputs` (for code cells)
- optional `execution_count`

The projection is forbidden from performing any semantic interpretation of code,
outputs, or metadata beyond extraction and verbatim preservation.

---

## 4. Event Mode

Event mode emits events describing the lifecycle of each cell.

### 4.1 Event Types

The following event families are canonical for notebook projection:

#### `cell_created`

Emitted when a new cell appears at index `<i>` relative to previously projected
state.

Payload:

```yaml
type: cell_created
cell_type: <"code"|"markdown"|other>
source: <verbatim-source-string>
metadata: <verbatim-metadata-object>
projection: …
```

#### `cell_updated`

Emitted when the source or metadata of an existing cell has changed.

Payload:

```yaml
type: cell_updated
cell_type: <cell-type>
source: <verbatim-source-string>
metadata: <verbatim-metadata-object>
projection: …
```

#### `cell_deleted`

Emitted when a previously projected cell no longer exists at index `<i>`.

Payload:

```yaml
type: cell_deleted
projection: …
```

#### `cell_executed`

Emitted for any cell that contains execution outputs, even if no source changed.

Payload:

```yaml
type: cell_executed
execution_count: <int|null>
outputs: <verbatim-output-list>
projection: …
```

### 4.2 Deterministic Ordering

Events MUST be emitted in increasing `<projection_order>` (0…N-1). Multiple
events for the same cell (e.g. `cell_updated` followed by `cell_executed`) MUST
preserve their original relative order.

### 4.3 Reducer Expectations

- `cell_created` introduces annotation-node state under the hood (the reducer is
  responsible for eventual representation in the graph).
- `cell_updated` mutates the annotation node with matching projection ID.
- `cell_deleted` removes the annotation node and incident annotation edges.
- `cell_executed` updates only execution metadata; no semantic edges are
  created.

The reducer MUST reject:

- missing or malformed projection metadata,
- `projection_order` mismatches,
- UUID collisions with different projection contexts.

---

## 5. Structural Mode

Structural mode represents notebook cells as annotation nodes with deterministic
`next` edges.

This mode is used for:

- snapshotting,
- bundle proposals,
- notebook → bundle acceptance,
- downstream views (similar to markdown + conversation projection).

### 5.1 Node Shape

Each cell at index `<i>` produces an annotation node:

```yaml
type: annotation
annotation_type: notebook_cell
metadata:
  cell_type: <"code"|"markdown"|other>
  metadata: <verbatim-metadata-object>
  projection:
    projection_type: notebook
    projection_source: <path>
    projection_order: <i>
    projection_id: <uuid>
body:
  content: <verbatim-source-string>
outputs:
  execution_count: <int|null>
  outputs: <verbatim-output-list>
```

Notes:

- Annotation content and outputs here are non-authoritative context or preview
  only.
- Canonical cell content and outputs are recorded via event mode; structural
  annotations may not be the sole carrier of replay-critical content.
- `outputs` may be omitted if not present.
- `metadata.metadata` holds notebook-native metadata; the name is preserved for
  compatibility with markdown/source-tree projection conventions (`metadata` as
  a structured dictionary vs `body.content` for user-authored text).

### 5.2 Deterministic Edges

For each adjacent cell `(i → i+1)`:

```yaml
type: semantic
semantic_type: next
from: <uuid(i)>
to: <uuid(i+1)>
metadata:
  projection:
    projection_type: notebook
    projection_source: <path>
```

Invariants:

- Exactly N-1 edges for N cells,
- Must form a single linear chain,
- Must not conflict with semantic DAG constraints enforced by the reducer,
- Projection metadata is mandatory.

---

## 6. Stability and Determinism

Notebook projection MUST be deterministic:

- identical input → identical UUIDs, event sequences, and structural bundles;
- ordering depends solely on explicit cell order, never on environment state;
- no reordering of cells or filling in of missing metadata;
- execution outputs preserved verbatim and compared lexically for update events.

No inference of:

- code semantics,
- outputs meaning,
- metadata structure beyond literal preservation.

---

## 7. CLI Requirements

Interfaces consuming this schema MUST expose:

```bash
python -m rhizome.tools.notebook_bridge \
    --in notebook.ipynb \
    --log events.jsonl \
    [--prev previous.ipynb] \
    [--mode events|structural]
```

- With `--mode events`, emit event log entries only.
- With `--mode structural`, emit a bundle of annotation nodes + next edges.
- With `--prev`, compute diffs for update/deletion events.
- Without `--prev`, every cell is treated as newly created.

CLI output MUST validate using:

- universal projection identity validator,
- projection metadata validator,
- reducer invariants for semantic edges (structural mode).

---

## 8. Relation to Other Surfaces

Notebook projection peers with:

- `source-tree-projection.md`
- `conversation-projection.md`
- `markdown` (future)
- bundle acceptance and snapshot viewer

Shared rules across all surfaces:

- projection identity is binding for determinism,
- `projection_order` drives deterministic sequencing,
- projection metadata must survive all reducers,
- no mutation of canonical YAML except through events.

---

## 9. Status

This schema is active and normative.  
All existing notebook bridge code, porcelain pathways, Behave/pytest tests, and
projection identity validators must conform to it.
