# Conversation Event Reducer

**Status:** Open  
**Tags:** projection, reducer, events  
**Enables:** docs/tasks/open/projection_event_mode_jsonl.md

---

## Summary

- Conversation `append_message` events emitted by `conversation_bundle --mode events` are not part of Schema v0, so `rhizome.event_log.replay_events` rejects them before they ever reach `rhizome.graph.reduce_events`, which in turn raises `ValueError: unsupported event type for reducer`.
- Those fixtures also lack the canonical `prev`/`hash` envelope fields that the event log uses to enforce integrity, so even if the reducer understood `append_message`, the log layer would still refuse to replay the file.
- This task defines the reducer/event-log bridge that materializes `annotation` nodes + `next` edges from conversation messages, allows the event log to accept hashed conversation fixtures, and unlocks the `Conversation → Events → Reducer → Viewer` flow so the JSONL contract work in `projection_event_mode_jsonl.md` can proceed.

## Background

- `conversation_bundle` has two modes: structural bundles emit annotation nodes/edges, while event mode emits `append_message` objects containing `role`, `content`, and projection metadata.
- `snapshot view` builds graphs by running `rhizome.event_log.replay_events` followed by `rhizome.graph.reduce_events`, so every event must satisfy the canonical envelope (`id`, `ts`, `prev`, `hash`) and match one of the reducer's supported event types.
- Without either translating conversation events into Schema v0 actions or extending the reducer/event log to work with `append_message`, the event-mode projection scenario documented in `projection_roundtrip_fts.md` will stay `@xfail`.

## Dependencies

- `schema/conversation-projection.md` (defines the projection metadata, payload invariants, and structural expectations that both modes must satisfy)
- `src/rhizome/conversation/projection.py` (emits `append_message` events and the structural bundle that we expect to mirror)
- `src/rhizome/event_log.py` (validates canonical envelopes and will need its allowed-types list + hashing helpers extended)
- `src/rhizome/graph.py` (reducer that needs to materialize conversation annotations/edges)
- `tests/data/transcript/cliptools_sample.md` (reference transcript whose structural bundle/edges define the target graph)
- `docs/tasks/open/projection_event_mode_jsonl.md` (downstream JSONL contract that depends on this reducer work to exercise round-trip fixtures)

## Symptoms

- `rhizome.graph.reduce_events` raises `ValueError: unsupported event type for reducer` when fed conversation fixtures because `append_message` is unknown.
- `rhizome.event_log.replay_events` rejects the JSONL before the reducer runs due to missing `prev`/`hash` fields and the unfamiliar `append_message` type.
- The `snapshot view --log` pipeline cannot complete the `{Conversation → Events → Reducer → Viewer}` round-trip documented in `projection_event_mode_jsonl.md`, leaving the scenario `@xfail`.

## Scope

1. Decide how conversation events should surface in the reducer: either translate `append_message` events into existing Schema v0 events (`annotation_created` + `edge_created`) before reduction or teach `rhizome.graph.apply_event` to consume `append_message` directly while still respecting the projection metadata and linear `next` chain.
2. Extend the reducer (and any helper utilities) so replaying conversation fixtures:
   - Validates `projection` metadata and `projection_order`.
   - Creates `annotation` nodes with `annotation_type: conversation_message`, tags for the role and origin, and bodies containing the message content.
   - Emits `semantic` `next` edges between consecutive messages so the structural projection can be reconstructed.
3. Guard against malformed projection metadata: make sure `projection` blocks include `projection_id`, enforce sequential `projection_order`, and error when `projection_source` or `projection_type` mutate mid-stream so the reducer surface invalid fixtures early.
4. Teach the canonical event log to handle conversation fixtures: add `append_message` to `ALLOWED_EVENT_TYPES`, confirm `prev`/`hash` can be assigned when `conversation_bundle` eventually writes JSONL lines (via `rhizome.event_log.append_events` or similar), and ensure `replay_events` can verify the chain.
5. Add regression coverage:
   - Produce a deterministic JSONL fixture (e.g., `tests/data/conversation/valid_events.jsonl`) matching the 2-turn transcript so both the writer (`conversation_bundle --mode events`) and `snapshot view --log` can replay the same sequence.
   - Assert via pytest/Behave that `rhizome.graph.reduce_events` applied to this fixture yields the same nodes/edges as the structural bundle created by the same transcript.

## Expected Behavior

- `rhizome.graph.apply_event` should accept `append_message` envelopes, validate their projection metadata via `validate_projection_metadata`, and materialize annotation nodes + deterministic `next` edges equivalent to the structural bundle.
- Event-mode fixtures should carry canonical `prev`/`hash` fields so `rhizome.event_log.replay_events` can verify the hash chain and deliver events to the reducer.
- The graph reconstructed from `tests/data/conversation/valid_events.jsonl` should be bit-for-bit identical (nodes/edges order sorted by `deterministic_*` helpers) to the graph produced by the structural bundle derived from `tests/data/transcript/cliptools_sample.md`.

## Implementation Notes

### Reducer extension

- Teach `rhizome.graph.apply_event` to handle `append_message` by:
  - Validating payload fields (`role`, `content`) and the `metadata.projection` block, ensuring `projection_id`, `projection_type`, `projection_source`, and `projection_order` are present and well-typed.
  - Using `validate_projection_metadata` to canonicalize the metadata and tag the resulting node with `projection:<origin>` and `role:<role>`.
  - Constructing an `annotation` node with `annotation_type: conversation_message`, a text body containing the message content, an empty semantic section, and metadata that mirrors the structural bundle.
  - Tracking the latest `(projection_order, projection_id)` per `projection_source` so consecutive messages emit `semantic_type: next` edges whose IDs are derived via `anchor_uuid("conversation", projection_source, f"{prev_order}->{curr_order}")` and that reuse the same projection metadata.
  - Raising `ValueError` when `projection_order` is missing, non-integer, or skips a value relative to the prior event for the same source, so unordered fixtures fail fast.

### Event log + fixture plumbing

- Add `append_message` to `ALLOWED_EVENT_TYPES` so the log accepts conversation envelopes.
- Update the conversation event writer (e.g., `rhizome.tools.conversation_bundle --mode events`) to call `rhizome.event_log.append_events` instead of dumping JSON lists, ensuring each appended line gets deterministic `prev`/`hash`, `context`, and `metadata`.
- Keep the writer's timestamps deterministic (e.g., reusing the projection timestamp per transcript) so the fixture matches the hashed lines checked into `tests/data/conversation/valid_events.jsonl`.
- Let `rhizome.event_log.replay_events` continue to verify the chain; the fixture will guard against regressions in the hash validation logic.

### Regression coverage

- Add `tests/data/conversation/valid_events.jsonl` representing the 2-turn transcript with canonical hashes so both the writer and `snapshot view` can replay it.
- Extend `tests/conversation/test_conversation_projection.py` (or a dedicated reducer test) to:
  - Replay the fixture with `rhizome.event_log.replay_events`.
  - Reduce the events via `rhizome.graph.reduce_events`.
  - Compare the deterministic nodes/edges to the structural bundle derived from `tests/data/transcript/cliptools_sample.md`, ensuring parity.
- Update `features/projection_roundtrip.feature` to round-trip the JSONL: run `conversation_bundle --mode events`, pipe it to `snapshot view --log`, and assert the viewer reducers finish without schema/hash errors.

## Testing

- `python -m pytest tests/conversation/test_conversation_projection.py` (with the new reducer assertions and fixture).
- `python -m behave features/projection_roundtrip.feature` once the event-mode JSONL and reducer wiring are updated.
- Run `rhizome.tools.conversation_bundle --mode events` on `tests/data/transcript/cliptools_sample.md` and feed the output to `snapshot view --log` to confirm the pipeline reads the fixture verbatim.

## Deliverables

- Reducer support for `append_message` events that materializes conversation annotations + deterministic `next` edges while preserving projection metadata.
- Event-log tooling updates so conversation fixtures carry canonical `prev`/`hash` chains and the new event type is accepted.
- Regression JSONL fixture under `tests/data/conversation/valid_events.jsonl`.
- Tests (unit/BDD) that prove `snapshot view --log <conversation fixture>` accepts the file and produces the structural graph.

## Acceptance Criteria

- `rhizome.graph.reduce_events(rhizome.event_log.replay_events(fixture_path))` succeeds without raising `ValueError` when consuming `append_message` and yields the same graph as the structural projection for `tests/data/transcript/cliptools_sample.md`.
- `snapshot view` accepts the conversation fixture without hash-chain errors and the reducer no longer rejects the event type.
- The JSONL contract work documented in `projection_event_mode_jsonl.md` can execute once this reducer bridge is in place.

## Notes

- This work is a prerequisite before un-`@xfail`-ing the `Conversation → Events → Reducer → Viewer` scenario in `projection_roundtrip_fts.md`.
- If teaching the reducer to consume `append_message` uncovers other mismatches (e.g., required metadata or ordering gaps), log them below and open new follow-up tasks in `docs/tasks/open/`.
- Keep the transcript ordering deterministic by relying on `projection_order` when generating `next` edges; do not depend on timestamps.

## Log

### 2025-12-01 12:34
- Realized while inspecting the JSONL contract that the reducer rejects conversation fixtures (`append_message` isn't an allowed Schema v0 event, and the entries lack canonical `hash`/`prev`). This reducer work must be completed before `projection_event_mode_jsonl.md` can be verified end-to-end.

### 2025-12-01 12:59
- Detailed the reducer + event-log bridge in this task doc, clarifying the metadata guards, deterministic `next` edges via `anchor_uuid`, and the hashed JSONL fixture/tests required to prove parity with the structural bundle. Next: start prototyping `append_message` handling in `rhizome.graph`, add the fixture under `tests/data/conversation`, and wire up the `projection_roundtrip` scenario once the pipeline can read the JSONL.
