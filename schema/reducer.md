# Event Reducer and Validation (Schema v0)

This note describes how Schema v0 events are applied to the Backbone Graph and
which invariants are enforced during replay. It complements `schema/event.md`,
`schema/node.md`, and `schema/edge.md`.

## Event Handling

Reducer entry points:

- `node_created`
  - Payload: `node` (canonical Node mapping).
  - Action: validate node structure, add to graph; fail if id already exists.
- `node_updated`
  - Payload: `prior_id`, `node`.
  - Action: validate node; `node.id` MUST equal `prior_id`; replace existing
    node; fail if missing.
- `node_deleted`
  - Payload: `id`.
  - Action: remove node and any incident edges.
- `edge_created`
  - Payload: `edge` (canonical Edge mapping).
  - Action: validate edge types/ids; ensure `from`/`to` nodes exist; enforce
    semantic DAG invariant; add edge; fail if id already exists.
- `edge_deleted`
  - Payload: `id`.
  - Action: remove edge if present (noop if absent).
- `meta_attached` / `meta_detached`
  - Payload: freeform `meta` attachment.
  - Action: **graph-level noop** in v0; higher layers may interpret.

## Invariants

- **Semantic DAG**: adding a `type: semantic` edge MUST NOT introduce a cycle.
- **Node existence**: edges must reference existing nodes.
- **ID uniqueness**: node/edge ids are unique within the graph.
- **Determinism**: reducers are pure with respect to event order; given the same
  ordered event log, graph state is identical.

## Validation Strategy

- Structural validation for nodes/edges is delegated to the canonical loaders
  (`load_node`, edge parsing).
- Reducer enforces:
  - edge endpoints exist,
  - semantic cycle check on insert,
  - id mismatches on updates.
- Meta events are ignored to keep the core graph stable; policy/view layers can
  extend behavior later without replay changes.

## Fixture Guidance

- Maintain golden JSONL logs under `tests/data/events/`:
  - `add_nodes.jsonl` – creates two nodes.
  - `add_edge_semantic.jsonl` – adds a semantic edge and passes DAG check.
  - `semantic_cycle_rejected.jsonl` – demonstrates enforcement (negative test).
- Pytest should replay logs into `BackboneGraph` and assert resulting `nodes`
  and `edges` dictionaries (or error for the cycle case).

## Snapshot Considerations

- Snapshotting (v0.3) can serialize `BackboneGraph` to deterministic JSON:
  - sort keys by id,
  - include node/edge payloads as stored,
  - exclude meta-event data (they are noops in v0).
- Snapshots are optional for v0.2 but should match reducer semantics exactly.
