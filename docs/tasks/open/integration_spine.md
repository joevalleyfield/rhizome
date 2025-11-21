# Task: Integration Spine (v0.4 Arc)

## Goal

Lock down the groundwork for layout/annotation handling, identifier stability,
and module boundaries so later arcs (flows, bundles, markdown, notebook bridge)
can ship without format churn.

## Why This Matters

- Layout/annotation conventions affect every downstream viewer and importer.
- ID stability determines whether replays and bundles remain addressable.
- Clear module seams keep notebook + viewer integrations from tangling core
  semantics.

## Deliverables

### Layout and Annotation Conventions

- Document edge usage for `annotation` vs `layout` in `schema/edge.md` adjunct
  text:
  - Annotation edges express narrative/commentary and MAY cycle.
  - Layout edges express view-only positioning/grouping and MAY cycle.
- Establish body/meta defaults for annotation nodes (e.g. `type: annotation`,
  `body.format: markdown`, `meta.tags` may include `layout:<view>`).
- Provide a small fixture set under `tests/data/layout_annotation/`:
  - `node_annotation.yaml` referencing a target via `annotation` edge.
  - `layout_overlay.yaml` showing layout edges.
  - Golden replay result to assert semantic DAG isolation.

### ID Stability Decisions

- Define ID policy in `schema/ARCHITECTURE.md` appendix:
  - Definitions: stable UUIDs checked into repo; updates retain IDs.
  - Instances: derived or generated UUIDs; may be regenerated during flow
    instantiation but logged via events.
  - Annotation/layout nodes: UUIDs; may include stable `name`/`slug` for views.
  - Events: UUIDv4 with optional deterministic seed for batch generation.
- Add helper in `src/rhizome/ids.py`:
  - `stable_uuid(namespace: UUID, name: str) -> str` for deterministic cases.
  - `random_uuid() -> str` for non-deterministic cases.
- Tests in `tests/ids/test_ids.py` covering determinism and uniqueness bounds.

### Module Structure for Future Notebook Integration

- Establish package seams without full implementation:
  - `rhizome.view`: read-only projections over graph/bundles/events.
  - `rhizome.layout`: helpers for layout edges and overlays.
  - `rhizome.notebook`: adapters; keep bus/graph dependencies shallow.
- Add stub modules with docstrings and TODOs to signal intended imports.
- Document the dependency direction (notebook → bus → graph, never UI ↔ core).

## Validation

- Pytest:
  - ID helper determinism.
  - Layout/annotation fixtures replay without violating semantic DAG.
- Markdownlint on new docs.

## Non-Goals

- No UI or rendering.
- No full notebook bridge implementation (handled in v0.9 task).
- No bundle/markdown heuristics here; this arc only defines safe surfaces for
  them to target.
