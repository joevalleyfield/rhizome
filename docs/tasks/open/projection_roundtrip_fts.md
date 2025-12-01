# Projection Round-Trip Feature Tests

**Status:** Open  
**Tags:** projection, bdd, verification, cli

---

## Summary

- Codify end-to-end flows for conversation, notebook, and source-tree
  projections so Behave scenarios guard deterministic graph rewrites.
- Drive visibility on mixed-projection wiring and projection metadata
  harmonization via CLI-level round-trip coverage.
- Provide regression anchors that invite Codex to dig into surface gaps
  without needing a runnable UI.

## Dependencies

- `schema/source-tree-projection.md`
- `schema/notebook-projection.md`
- `schema/conversation-projection.md`
- `viewer_snapshot_determinism.md`
- `projection_metadata_harmonization.md`

## Scope

Create a Behave feature file `features/projection_roundtrip.feature` that
exercises the following user-visible flows. Each scenario should describe the
fixture, CLI invocation, expected projection artifacts, and viewer output so
that the reducer/CLI layers are fully exercised.

1. **Conversation → Structural Bundle → Viewer**  
   - Input: 2-turn transcript fixture  
   - Action: `conversation_bundle --mode structural`  
   - Expect: 2 annotation nodes, a `next` edge, stable metadata, and viewer
     output that surfaces role/order information.

2. **Conversation → Events → Reducer → Viewer**  
   - Input: same transcript  
   - Action: `conversation_bundle --mode events` → `snapshot view`  
   - Expect: 2 valid JSONL lines, reducer builds conversation nodes, viewer
     output names projection metadata. (*Fail until JSONL writer/reducer hooks
     are fixed.*)

3. **Notebook → Structural Bundle → Viewer**  
   - Input: simple `.ipynb` with two cells  
   - Action: `notebook_bridge --mode structural`  
   - Expect: two annotation nodes, deterministic `next` chain, preserved
     bodies/metadata, viewer reflecting outputs.

4. **Notebook → Events → Reducer → Viewer**  
   - Action: `notebook_bridge --mode events` → `snapshot view`  
   - Expect: deterministic `cell_created` events, validated identities, reducer
     rebuilds annotation nodes.

5. **Source-Tree → Structural Bundle → Viewer**  
   - Input: tiny directory with two files  
   - Action: `source_tree --format json`  
   - Expect: nodes map to files with stable UUIDs, deterministic ordering,
     section edges preserved, viewer surfaces canonical content.

6. **Mixed Projection (Conversation + Notebook)**  
   - Action: concatenate JSONL from notebook + conversation → `snapshot view`  
   - Expect: reducer folds into one BackboneGraph, identities preserved, no
     invariants violated, viewer deterministically reflects combined graph.

7. **Mixed Projection (Conversation + Source-Tree)**  
   - Action: concatenate conversation events with source-tree structural events
     → `snapshot view`  
   - Expect: reducer processes both sources cleanly and viewer unifies nodes.

## Acceptance Criteria

- Behave feature runs via `ci-local.sh` (Behave stage included).  
- Structural scenarios must pass on the first run.  
- Event-mode scenarios are allowed to fail under `@xfail` metadata until the
  JSONL writer and reducer hooks are corrected.  
- Mixed-projection scenarios pass once the integration gaps are resolved.  
- Every scenario confirms viewer output describes projection metadata/order
  deterministically.

## Notes

- This documentation serves as the high-level BDD entry point that surfaces
  behaviors requiring maintenance or enhancement.  
- Each failing scenario should produce a discoverable follow-up task (this
  document has a matching log entry below).

## Log

### 2025-12-01 1223
- Event-mode conversation projection currently emits malformed JSONL, so the
  `Conversation → Events → Reducer → Viewer` scenario stays marked as `@xfail`
  until the writer and eventual reducer hook can consume valid JSON lines.
