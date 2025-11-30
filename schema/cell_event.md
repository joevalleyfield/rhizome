# Cell Event Schema v0.9 (draft)

This document defines the canonical representation of notebook **cell events**
for Schema v0.9. Cell events extend `schema/event.md` with payloads that capture
notebook cell lifecycle and execution while preserving existing determinism
guarantees.

Cell events are **first-class** log entries: they project directly into the
Backbone Graph as `annotation` nodes (cells) and stable execution metadata.

---

## 1. Event Types

Cell integration introduces four logical event types:

```text
cell_created
cell_updated
cell_deleted
cell_executed
```

These complement the core event types in `schema/event.md`. Reducers MAY project
them into `node_*` mutations; viewers and snapshots MUST treat them as stable,
deterministic events.

---

## 2. Common Payload Shape

All cell events carry a `cell` object as their primary payload, except
`cell_deleted` which only requires an `id`. Canonical key order within `cell`:

```text
id
notebook_id
cell_id
cell_type
language
source
metadata
outputs
```

Fields:

- `id` – REQUIRED. Stable cell address (`cell:<notebook-id>/<uuid>`).
- `notebook_id` – REQUIRED. Notebook/session identifier.
- `cell_id` – REQUIRED. UI/bridge-facing UUID (mirrors `id` suffix).
- `cell_type` – OPTIONAL. One of `code | markdown | raw`. Default `code`.
- `language` – OPTIONAL. Language hint (e.g., `python`, `markdown`).
- `source` – REQUIRED. Full cell contents as a string.
- `metadata` – OPTIONAL object (execution_count, position/order, tags, collapsed
  state, UI hints). Keys MUST be deterministic when serialized. Supported keys:
  - `order`: mapping with `position` (int) and optional `key` (string).
  - `tags`: list of strings (e.g., `notebook:<id>`, `projection:markdown`).
  - `execution_count`: int hint from kernel/session.
  - other UI hints are permitted; unknown keys are ignored.
- `outputs` – OPTIONAL, REQUIRED only for `cell_executed`. List of deterministic
  output records (see Section 3).

Serializers SHOULD emit keys in the order above to minimize spurious diffs.

---

## 3. Execution Outputs (`cell_executed`)

`cell_executed` captures immutable execution results. Payload includes `cell`
with an `outputs` list; each entry keeps deterministic keys:

```yaml
type: stream | display_data | execute_result | error
text: <string?> # for stream/text outputs
data: <object?> # mime-bundle for rich outputs
error: <object?> # {ename, evalue, traceback[]} for errors
execution_count: <int?> # optional execution counter
duration_ms: <int?> # optional wall-clock duration
timestamp: <string?> # ISO 8601 UTC when execution completed
```

Reducers SHOULD preserve ordering as received (event order is the source of
truth). Unknown fields MUST be ignored, not rejected.

---

## 4. Event Shapes

### 4.1 `cell_created`

Introduces a new cell.

```yaml
type: cell_created
payload:
  cell: <Cell> # no outputs field
```

Reducers MUST fail if `cell.id` already exists.

### 4.2 `cell_updated`

Replaces an existing cell’s contents/metadata.

```yaml
type: cell_updated
payload:
  prior_id: <string> # MUST equal cell.id
  cell: <Cell> # full replacement, no outputs
```

Reducers MUST fail if `prior_id` does not exist.

### 4.3 `cell_deleted`

Removes a cell.

```yaml
type: cell_deleted
payload:
  id: <string> # cell.id
```

### 4.4 `cell_executed`

Captures an execution result; immutable once emitted.

```yaml
type: cell_executed
payload:
  cell: <Cell> # MUST include outputs; other fields mirror latest cell state
```

Reducers SHOULD project this as an execution append/update without mutating
previous outputs.

Example:

```yaml
id: 96e79c32-7f65-4d8c-8133-8aa3146305f8
ts: 2025-01-01T00:00:02Z
type: cell_executed
actor: notebook_bridge
context: nb-1
payload:
  cell:
    id: cell:nb-1/c1
    notebook_id: nb-1
    cell_id: c1
    cell_type: code
    language: python
    source: x = 1
    metadata:
      order: { position: 0 }
      tags: [notebook:nb-1]
      execution_count: 1
    outputs:
      - type: stream
        text: "hello\n"
```

---

## 5. Projection Guidance

- Cells map to `annotation` nodes keyed by `cell:*`.
- `cell_created` → `node_created`; `cell_updated` → `node_updated`;
  `cell_deleted` → `node_deleted`.
- `cell_executed` → deterministic execution append (e.g., node body `execution`
  list) rather than destructive rewrite.
- Deterministic ordering: rely on event order; keep stable key ordering in node
  bodies and viewer/snapshot outputs.

---

## 6. Compatibility Notes

- Unknown keys MUST be ignored to allow forward-compatible enrichments.
- Envelope fields (`id`, `ts`, `actor`, `context`, `prev`, `hash`) follow
  `schema/event.md`.
- Implementations MAY store events as JSONL or YAML; shapes are identical.
