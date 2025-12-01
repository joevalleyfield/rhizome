# Task: Flow Instantiation (v0.5 Arc)

## Goal

Enable the first complete structural loop in Rhizome:

```text
YAML flow spec
    → instance nodes
    → semantic edges
    → events
    → reducer
    → BackboneGraph
```

This is the earliest demonstration that Rhizome can _materialize structure_
deterministically from user-authored specifications.

## Why This Matters

- Establishes the core “metabolism” of the system.
- Connects representation → events → graph in a concrete way.
- Creates the first artifact that looks and feels like a flow.
- Exercises load_node, dump_node, event emission, and graph reducer end-to-end.

## Deliverables

### Library

- Module: `rhizome.flows.simple_flow`
- Function:
  - `build_flow(spec_path: Path, output_dir: Path) -> List[EventDict]`
    - Loads YAML spec.
    - Loads referenced definition nodes.
    - Generates:
      - instance-node YAMLs (type: instance)
      - semantic edges linking them
    - Emits a deterministic sequence of events (`node_created`, `edge_created`).

### Output Structure

```text
artifacts/flows/<flow_name>/
    node_<id>.yaml
    edge_<id>.yaml (optional)
    events.jsonl (optional convenience file)
```

### Tests

- pytest:
  - Spec → generated instance nodes
  - Spec → deterministic events
  - Events → BackboneGraph equivalence
- behave:
  - Feature: “Flow instantiation produces a complete graph”

## Non-Goals

- No code execution or runtime semantics.
- No notebook or Markdown integration.
- No inference or heuristics — the spec must be explicit.

## Dependencies

- Node loader + dump_node (complete)
- Event schema + event log + reducer (complete)
- Graph semantic DAG validation (complete)
