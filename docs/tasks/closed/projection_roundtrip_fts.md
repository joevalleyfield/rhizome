# Projection Round-Trip Feature Tests

**Status:** Closed  
**Tags:** projection, bdd, verification, cli

---

## Summary

- Codified conversation, notebook, and source-tree projection round-trips in
  `features/projection_roundtrip.feature`.
- Verified the JSONL contract across conversation events, notebook bridges, and
  source-tree projections so `snapshot view` now consumes every path
  deterministically.
- Added mixed-projection coverage that proves the reducer merges conversation
  logs with notebook or source-tree slices without hash errors.

## Dependencies

- `schema/source-tree-projection.md`
- `schema/notebook-projection.md`
- `schema/conversation-projection.md`
- `viewer_snapshot_determinism.md`
- `projection_metadata_harmonization.md`

## Scope

`features/projection_roundtrip.feature` now contains six CLI-driven scenarios:

1. **Conversation → Structural Bundle → Viewer**
   - Runs `conversation_bundle --mode structural` on the Tampermonkey fixture
     and views the resulting bundle.

2. **Conversation → Events → Reducer → Viewer**
   - Runs `conversation_bundle --mode events` → `snapshot view` to prove the new
     JSONL writer + reducer bridge works.

3. **Notebook → Events → Reducer → Viewer**
   - Bridges a simple notebook JSON into events, renders the snapshot, and
     confirms `role=next` shows up in the viewer text.

4. **Source-Tree → Structural Bundle → Viewer**
   - Applies `source_tree --nodes-dir ... --apply` on a tiny node set and
     renders the viewer text to ensure `section`/`next` metadata is surfaced.

5. **Mixed Projection (Conversation + Notebook)**
   - Appends the notebook events to the conversation fixture, replaying the
     merged JSONL via `snapshot view`.

6. **Mixed Projection (Conversation + Source-Tree)**
   - Appends the source-tree events to the conversation fixture and confirms
     `snapshot view` shows the combined graph.

## Acceptance Criteria

- `python -m behave features/projection_roundtrip.feature` passes and exercises
  all scenarios.
- Structural steps for conversation and source-tree projections report the
  expected node/edge counts and describe role/section metadata.
- Event-mode steps for conversation and notebook run deterministically thanks to
  the new JSONL contract and reducer support.
- Mixed-projection steps succeed when notebook or source-tree events append onto
  the conversation fixture without violating the hash chain.

## Testing

- `python -m behave features/projection_roundtrip.feature`

## Notes

- This document now records the BDD harness that ensures `snapshot view` can
  replay conversation, notebook, and source-tree projections, both individually
  and when merged.
- Follow-up tasks may focus on expanding the structural DSL (e.g., a dedicated
  notebook structural exporter) now that the event-driven path is stable.

## Log

### 2025-12-01 1223

- Event-mode conversation projection currently emits malformed JSONL, so the
  `Conversation → Events → Reducer → Viewer` scenario stays marked as `@xfail`
  until the writer and eventual reducer hook can consume valid JSON lines.

### 2025-12-01 1315

- Implemented the full Behave harness in
  `features/projection_roundtrip.feature`, covered conversation
  structural/events, notebook events, source-tree projections, and the mixed
  cases; all scenarios now pass with the canonical JSONL contract.
