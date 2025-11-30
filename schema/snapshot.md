# Snapshot Semantics v0 (Draft)

This document defines what Rhizome snapshots capture, what they exclude, and how
they align with the annotation/projection contract.

## Scope

Snapshots are deterministic captures of reducer state for fast-open and
comparison. They include:

- Nodes (type, id, name, semantic, body, meta)
- Edges (id, type, from, to, role, projection metadata)
- Ordering identical to viewer JSON to keep fixtures stable

Snapshots exclude:

- Ephemeral execution state (runtime artifacts, cell outputs beyond what is in
  nodes)
- UI-only metadata (layout coordinates, view state)
- Incremental history; snapshots are point-in-time, not logs

## Shape

Serialized as JSON:

```json
{
  "nodes": {
    "<node_id>": {
      "type": "...",
      "id": "...",
      "name": "...",
      "semantic": { "inputs": [], "outputs": [], "edges": [] },
      "body": { "format": "...", "content": <string|object|list> },
      "meta": {
        "tags": ["..."],
        "created": "2025-01-01T00:00:00Z",
        "modified": null,
        "order": { "position": 0, "key": "anchor#0" },
        "role": "...",
        "state": "...",
        "thread": "...",
        "projection_hints": { "source": "...", "path": "...", "anchor": "...", "slug": "...", "uuid": "..." },
        "lineage": { "parent": "...", "thread": "..." }
      }
    }
  },
  "edges": {
    "<edge_id>": {
      "id": "...",
      "type": "semantic|annotation|layout",
      "from": "...",
      "to": "...",
      "role": "...",
      "projection": { "source": "...", "path": "...", "anchor": "...", "slug": "...", "uuid": "..." }
    }
  }
}
```

Fields are omitted when empty (e.g., no `projection_hints`).

## Determinism

- Nodes and edges are sorted by id during save.
- Body content is stored verbatim; reducers/viewers use stable ordering helpers.
- Projection metadata is preserved for debugging/identity resolution but is
  treated as advisory.

## Compatibility

- Matches viewer JSON output (`viewer graph --format json`) for the same graph.
- Round-trips through `load_snapshot` → `view_graph` without schema loss.
- Aligns with annotation/projection contract: annotation meta and projection
  hints are retained; edge projection payloads are optional but preserved.

## Fast-Open Notes

Notebook fast-open can load snapshots directly; projection/annotation metadata
in snapshots avoids ambiguity when reconstructing cell/annotation identity
without replaying logs.
