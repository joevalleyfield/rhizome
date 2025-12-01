# Task: Bundles as First-Class Units (v0.6 Arc)

**Status:** Completed  
Bundle format, library, CLI, fixtures, and tests are in place; porcelain +
Behave coverage exercise bundle sublogs and acceptance flows.

## Goal

Introduce **Bundles** as explicit containers for related nodes, edges, and
events. A bundle is _not_ canonical graph state — it is a curated view or
working set.

## Why This Matters

- Enables multi-node operations and “thinking sessions”.
- Mirrors what notebooks, documents, and design files already imply.
- Sets the foundation for Markdown imports, viewer slices, and notebook bridges.
- Allows users (and agents) to reason in scoped subsets of the graph.

## Deliverables

### Bundle Format (non-canonical, YAML)

```yaml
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

Implemented in `src/rhizome/bundles.py` with:

- `load_bundle(path: Path) -> Bundle`
- `bundle_from_graph(graph: BackboneGraph, selector: Callable,`
  `bundle_id: Optional[str] = None)`
  `→ Bundle`
- `bundle_to_event_sublog(bundle, log_path) → List[EventLogEntry]`

### Semantics

- Bundles NEVER mutate canonical graph state.
- Bundles may reference:
  - nodes
  - edges
  - specific event slices (optional)
- Bundles support **projection**, not **materialization**:
  - A bundle can be replayed into an empty graph to reconstruct the view it
    represents.

### Tests

- pytest:
  - Bundle load/dump round trip
    (`tests/bundles/test_bundles.py::test_load_bundle_round_trip`)
  - Bundle → sublog → replay → equivalent graph
    (`tests/bundles/test_bundle_sublog.py`)
  - Acceptance plumbing validated (`tests/bundles/test_bundle_acceptance.py`)
- behave:
  - Bundle sublog and porcelain flows (`features/bundle_cli.feature`,
    `features/porcelain_bundle.feature`)

## Non-Goals

- No UI.
- No schema enforcement beyond minimal structure.
- No automatic bundle inference (that comes from Markdown importer).

---

## Immediate Next Steps

None — demos, fixtures, and Behave coverage landed (see
`examples/porcelain-bundle-demo`, `tests/data/bundles/`, bundle CLI + porcelain
scenarios). Future bundle metadata policy changes will ride with broader schema
updates.
