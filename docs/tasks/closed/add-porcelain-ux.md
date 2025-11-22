# Feature: Porcelain UX Layer (CLI + User-Facing Operations)

**Status:** Closed  
**Owner:** TBD  
**Milestone:** Porcelain MVP  
**Tags:** porcelain, cli, ux, schema-v0, nodes, edges, events

---

## Summary

Introduce the **porcelain user experience layer** for Rhizome: a set of human-oriented CLI commands that wrap the existing Schema v0 plumbing (nodes, edges, events, reducers, snapshots, flows). The porcelain layer provides the first *usable* interface for creating, editing, linking, annotating, and inspecting Rhizome graph state without directly manipulating YAML or JSON events.

This feature turns Rhizome from a collection of primitives into a tool a user can work in.

---

## Motivation

Current capabilities include:

- canonical node loader/dumper (definition/instance/annotation)
- semantic DAG enforcement
- standalone edges
- deterministic event log with hash chaining
- flow instantiation
- snapshot + viewer output (text + DOT)
- bundle parsing

What’s **missing** is the *UX layer* that ties these primitives into operations a user can actually perform:

- create a new definition node without hand-authoring YAML  
- write annotations without knowing the node schema  
- create semantic edges without constructing events  
- inspect the graph from the CLI as a structured artifact  
- reason in terms of meaningful names instead of UUIDs  

The porcelain layer provides these workflows.

---

## Goals

The porcelain layer MUST:

1. **Expose a stable CLI surface** for user-facing tasks.  
2. **Generate valid Schema v0 events** under the hood.  
3. **Resolve human names to UUIDs** for nodes + edges.  
4. **Create/edit nodes** using canonical templates.  
5. **Create semantic + annotation edges** via friendly verbs.  
6. **View graph state** via reducer + snapshot logic.  
7. **Operate entirely from the filesystem** (git-like workflow).  

It MUST NOT:

- hide the underlying YAML files (users can edit them directly)  
- bypass event logs (all mutations emit events)  
- introduce semantics not already represented in the node/edge schemas  

---

## Out of Scope (for this task)

- Notebook integration  
- Model-assisted primitives  
- Custom views / UI layers  
- Flow editor UI  
- Bundle execution semantics beyond existing plumbing  

These may build on the porcelain layer later.

---

## Proposed CLI Surface

### `rhizome new`
Create new nodes of various types.

```
rhizome new definition NAME
rhizome new instance NAME --of DEFINITION
rhizome new annotation NAME --md FILE
```

### `rhizome edit`
Open a node’s YAML file in `$EDITOR`.

```
rhizome edit NAME
```

### `rhizome link`
Create semantic edges.

```
rhizome link A uses B
rhizome link A implements B
```

### `rhizome annotate`
Attach annotation nodes to target nodes.

```
rhizome annotate TARGET --md comment.md
```

### `rhizome graph view`
Render text or DOT graphs.

```
rhizome graph view --log events.jsonl
rhizome graph view --snapshot snapshot.json --format dot
```

### `rhizome snapshot save`
Materialize deterministic state.

```
rhizome snapshot save --log events.jsonl --out snapshot.json
```

### `rhizome log`
Wraps event append/replay.

```
rhizome log append <event.json
rhizome log replay
```

### Additional optional commands (stretch)
- `rhizome rename`
- `rhizome delete`
- `rhizome bundle propose`
- `rhizome bundle apply`
- `rhizome bundle sublog` (porcelain wrapper over existing bundle CLI)

---

## Implementation Plan

### Phase 1 — Skeleton Commands (No Logic Yet)
- Create `src/rhizome/porcelain/`
- Add CLI entry group `rhizome` with subcommands:
  - `new`, `edit`, `link`, `annotate`
  - `graph`, `snapshot`, `log`

All commands accept args, print help, and exit cleanly.

### Phase 2 — Node Creation Templates
- Templates for `definition`, `instance`, `annotation` nodes
- Automatic UUID generation
- Canonical YAML emission via existing `dump_node`

### Phase 3 — Name Resolution
- Add local registry scanning under `nodes/`
- Map NAME → node.id  
- Fall back to fuzzy match or require explicit UUID

### Phase 4 — Event Emission
- Wrap:
  - `node_created`
  - `node_updated`
  - `edge_created`
  - `meta_attached`
- Append to log using `append_events`

### Phase 5 — Graph Tools
- Wire porcelain commands to existing:
  - `snapshot.save_snapshot`
  - `snapshot.load_snapshot`
  - `view_graph`
  - DOT view

### Phase 6 — Documentation + Examples
- Update porcelain README
- Add example project in `examples/porcelain-demo/`
- Add smoke tests in `tests/porcelain/`

---

## Risks / Unknowns

- Name-to-UUID resolution needs robust conventions.  
- Some commands (e.g. annotation) may want richer UX in the future.  
- Integrating flows cleanly might require a porcelain-specific wrapper.  
- Editing YAML in-place risks schema drift; but porcelain creation mitigates this.  

---

## Success Criteria

**The porcelain layer is complete when:**

1. A user can:
   - initialize a directory
   - create two definition nodes
   - link them via a semantic edge
   - annotate one with markdown
   - replay the event log
   - view the graph via DOT and text

2. All operations emit Schema v0 events with valid payloads.

3. No user ever has to hand-author YAML again unless they *want* to.

4. The porcelain README examples execute end-to-end using only the CLI.

---

## Artifacts / Deliverables

- `src/rhizome/porcelain/` (new package)  
- CLI entrypoints for porcelain commands  
- Node template library  
- Name resolution registry  
- Updated README with porcelain docs  
- Example flow in `examples/porcelain-demo/`  
- Test suite for porcelain operations  

---

## Dependencies

- `schema/node.md` (stable)
- `schema/edge.md` (stable)
- `schema/event.md` (stable)
- Working reducer + snapshot (already implemented)

No external dependencies.

---

## Notes

This task is intentionally broad: it defines the **target user experience** of Rhizome.  
Individual subcommands will almost certainly split into smaller tasks.  
The goal here is to establish the complete UX surface so the roadmap has traction.

### Next moves (as of current state)
- Porcelain core is landed (create/link/annotate/snapshot/view/log) with interactive disambiguation and tests.
- Priorities to keep pressure on the capability surface:
  - Add a porcelain-aware bundle/flow demo (or subcommand) that:
    - Starts from the porcelain demo state.
    - Generates a bundle proposal (markdown or selected nodes).
    - Produces a sublog via `bundle_to_event_sublog`.
    - Replays/views the sublog using porcelain `graph view`.
  - Document this in `examples/` with a short README/script and wire a smoke test (pytest or Behave).
  - Consider exposing `rhizome bundle sublog` (porcelain front) if ergonomics warrant it.
