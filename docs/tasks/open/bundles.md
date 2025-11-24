# Task: Bundles as First-Class Units (v0.6 Arc)

## Goal

Introduce **Bundles** as explicit containers for related nodes, edges, and events.
A bundle is *not* canonical graph state — it is a curated view or working set.

## Why This Matters

- Enables multi-node operations and “thinking sessions”.
- Mirrors what notebooks, documents, and design files already imply.
- Sets the foundation for Markdown imports, viewer slices, and notebook bridges.
- Allows users (and agents) to reason in scoped subsets of the graph.

## Deliverables

### Bundle Format (non-canonical, YAML)

```
id: <bundle-id>
name: <string?>
nodes: [<node-id>, ...]
edges: [<edge-id>, ...]
events: [<event-id>, ...]        # optional
metadata:
  description: <string?>
  tags: [...]
```

### Library

New module: `rhizome.bundles`

Functions:

- `load_bundle(path: Path) -> Bundle`
- `bundle_from_graph(graph: BackboneGraph, selector: Callable) → Bundle`
- `bundle_to_event_sublog(bundle, log_path) → List[EventLogEntry]`

### Semantics

- Bundles NEVER mutate canonical graph state.
- Bundles may reference:
  - nodes
  - edges
  - specific event slices (optional)
- Bundles support **projection**, not **materialization**:
  - A bundle can be replayed into an empty graph to reconstruct the view it represents.

### Tests

- pytest:
  - Bundle load/dump round trip
  - Bundle → sublog → replay → equivalent graph
- behave:
  - Feature: “Bundle isolates the working set”

## Non-Goals

- No UI.
- No schema enforcement beyond minimal structure.
- No automatic bundle inference (that comes from Markdown importer).

---

## Immediate Next Steps

- Add a small bundle demo under `examples/` that scopes a subset of a flow, runs `bundle sublog`, replays, and views text/DOT; document commands and expected outputs.
- Capture fixtures: bundle YAML + sublog JSONL + expected DOT/text snapshots under `tests/data/` and assert replay equivalence in pytest.
- Behave scenario: “bundle sublog isolates working set” using porcelain or tools to replay and check nodes/edges.
- Clarify bundle metadata/scoping rules in `schema/ARCHITECTURE.md` or adjacent doc; note log-integration expectations.
- Consider a porcelain convenience wrapper (or doc) for sublog/export flows if ergonomics benefit.
