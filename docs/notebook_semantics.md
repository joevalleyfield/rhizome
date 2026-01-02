# Notebook Semantics (v0.9 design target)

This document defines how notebooks map onto Rhizome’s event model, reducer, and
viewer/snapshot surfaces. It is a semantic contract, not an implementation
guide.

## Cell model

- **Cell identity:** Each cell is addressable via a stable id (e.g.
  `cell:<notebook-id>/<cell-uuid>`). Cells are first-class log entities, not
  ephemeral UI affordances.
- **Cell contents:** A cell carries source text (code/markdown), language, and
  metadata (order/index, tags, execution info).
- **Cell → bundle:** A notebook is represented as a bundle of cell nodes and
  their outputs; cells are nodes of `type: annotation` or `type: instance`
  depending on projection.

## Cell events

- **cell_created / cell_updated / cell_deleted:** Mutations to cell text,
  language, metadata. These map to node\_\* events with a notebook-specific
  schema in the payload.
- **cell_executed:** Captures an execution result (outputs, error state,
  provenance). Emitted as an event (likely `meta_attached` or a dedicated
  `cell_executed` type that projects to an annotation node).
- **Ordering:** Events carry `ts` and `id` and follow the same deterministic
  ordering guarantees as other log events. Execution ordering is explicit via
  event order, not inferred.

## Replay model

- **Open notebook:** Load event log (or snapshot) → reducer reconstructs cell
  nodes and their outputs → viewer materializes graph/bundle views for UI.
- **Snapshots:** Treated as canonical reducer state for fast open; viewer
  supports `--snapshot` JSON/DOT/text rendering for notebook adapters.
- **Determinism:** Reducer + viewer deterministic ordering ensures a notebook
  replays to the same cell map and outputs when given the same log/snapshot.

## Invariants

- Cells are read-only to the viewer; mutations go through events.
- Execution results are immutable once emitted; re-runs append new events.
- Bundle scope: notebooks are bundles; subgraphs for notebooks respect bundle
  membership when rendered via viewer.
- No hidden state: all cell mutations and executions are event-sourced.

## Integration surfaces

- **Porcelain:** Notebook-facing commands emit cell events; reuse porcelain
  prompts/validation where possible.
- **Viewer:** Primary read-only surface for notebook UIs; supports graph/events/
  bundle renders from logs or snapshots in text/DOT/JSON.
- **Snapshot CLI:** Fast path for loading notebook state without replaying logs.

## Milestones (v0.9)

- Define cell event schema in `schema/` (including execution payload shape).
- Implement cell node projection in reducer (likely `annotation` nodes keyed by
  cell id) with deterministic ordering.
- Add viewer verbs/lenses for `nodes`/`edges` or explicit `cells` view if needed
  by adapters.
- Notebook adapter shim: open log/snapshot → fetch viewer JSON → reconstruct
  cell map in UI.

## Future extensions

- **Snapshot diff:** Compare notebook snapshots to show cell-level changes.
- **Provenance trails:** Link cell executions to upstream bundles/edges.
- **Annotations:** Surface cell-produced annotations as explicit edges/nodes for
  downstream viewers and multi-agent edits.
