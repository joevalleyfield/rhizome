# Snapshot Semantics Alignment — Task

## Goal
Align snapshot generation and fast-open behavior with the new annotation and projection contract.

## Scope
- Define what snapshot captures: nodes, edges, annotations.
- Define what snapshot does NOT capture: UI-only metadata, ephemeral execution state.
- Match snapshot shape to viewer JSON.
- Ensure notebook fast-open uses snapshots without ambiguity.

## Artifacts
- `schema/snapshot.md`
- Update `src/rhizome/snapshot/encode.py` and `decode.py`
- Round-trip tests

## Acceptance
Snapshot JSON is stable, replayable, and compatible with the annotation contract.