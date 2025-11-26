# Notebook Cell Event Schema v0 — Task

## Goal

Define the event shapes for create/update/delete/execute of notebook cells so the event log can represent notebook state without UI dependencies.

## Scope

- Canonicalize fields: language, source, metadata, execution_count, outputs.
- Define payload structures for each event kind.
- Define identity rules for cells (mapping to annotation/instance nodes).
- Reducer projection rules for cell → node graph representation.
- Deterministic ordering: cell lists must remain stable.
- Minimal wire format that supports both fast-open and replay.

## Artifacts

- `schema/cell_event.md`
- Updates to `schema/event.md`
- Reducer hooks under `src/rhizome/reducer/notebook_cells.py`
- Test fixtures under `tests/notebook/cell_events/`

## Acceptance

Event replay must reconstruct the same notebook state as a direct load.
Outputs must be represented without depending on UI conventions.

