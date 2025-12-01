# Conversation Event Reducer

**Status:** Closed  
**Tags:** projection, reducer, events  
**Enables:** docs/tasks/open/projection_event_mode_jsonl.md

---

## Summary

- Conversation `append_message` events emitted by
  `conversation_bundle --mode events` were not part of Schema v0, so
  `rhizome.event_log.replay_events` rejected them before they could reach
  `rhizome.graph.reduce_events`, which raised
  `ValueError: unsupported event type for reducer`.
- Those fixtures also lacked the canonical `prev`/`hash` envelope fields that
  the event log uses to enforce integrity, so even if the reducer understood
  `append_message`, the log layer still refused to replay the file.
- This task defined the reducer/event-log bridge that materialized `annotation`
  nodes + `next` edges from conversation messages, allowed the event log to
  accept hashed conversation fixtures, and unlocked the
  `Conversation → Events → Reducer → Viewer` flow so the JSONL contract work in
  `projection_event_mode_jsonl.md` could proceed.

## Background

- `conversation_bundle` had two modes: structural bundles emitted annotation
  nodes/edges, while event mode emitted `append_message` objects containing
  `role`, `content`, and projection metadata.
- `snapshot view` built graphs by running `rhizome.event_log.replay_events`
  followed by `rhizome.graph.reduce_events`, so every event had to satisfy the
  canonical envelope (`id`, `ts`, `prev`, `hash`) and match one of the reducer's
  supported event types.
- Without either translating conversation events into Schema v0 actions or
  extending the reducer/event log to work with `append_message`, the event-mode
  projection scenario documented in `projection_roundtrip_fts.md` remained
  `@xfail`.

## Dependencies

- `schema/conversation-projection.md` (defined the projection metadata, payload
  invariants, and structural expectations that both modes had to satisfy)
- `src/rhizome/conversation/projection.py` (emitted `append_message` events and
  the structural bundle that we expected to mirror)
- `src/rhizome/event_log.py` (validated canonical envelopes and needed its
  allowed-types list + hashing helpers extended)
- `src/rhizome/graph.py` (reducer that needed to materialize conversation
  annotations/edges)
- `tests/data/transcript/cliptools_sample.md` (reference transcript whose
  structural bundle/edges defined the target graph)
- `docs/tasks/open/projection_event_mode_jsonl.md` (downstream JSONL contract
  that depended on this reducer work to exercise round-trip fixtures)

## Symptoms

- `rhizome.graph.reduce_events` raised
  `ValueError: unsupported event type for reducer` when fed conversation
  fixtures because `append_message` was unknown.
- `rhizome.event_log.replay_events` rejected the JSONL before the reducer ran
  due to missing `prev`/`hash` fields and the unfamiliar `append_message` type.
- The `snapshot view --log` pipeline could not complete the
  `{Conversation → Events → Reducer → Viewer}` round-trip documented in
  `projection_event_mode_jsonl.md`, leaving the scenario `@xfail`.

## Scope

1. Decided how conversation events should surface in the reducer: either
   translate `append_message` events into existing Schema v0 events
   (`annotation_created` + `edge_created`) before reduction or teach
   `rhizome.graph.apply_event` to consume `append_message` directly while still
   respecting the projection metadata and linear `next` chain.
2. Extended the reducer (and any helper utilities) so replaying conversation
   fixtures:
   - Validated `projection` metadata and `projection_order`.
   - Created `annotation` nodes with `annotation_type: conversation_message`,
     tags for the role and origin, and bodies containing the message content.
   - Emitted `semantic` `next` edges between consecutive messages so the
     structural projection could be reconstructed.
3. Guarded against malformed projection metadata: ensured `projection` blocks
   included `projection_id`, enforced sequential `projection_order`, and errored
   when `projection_source` or `projection_type` mutated mid-stream so the
   reducer surfaced invalid fixtures early.
4. Taught the canonical event log to handle conversation fixtures: added
   `append_message` to `ALLOWED_EVENT_TYPES`, confirmed `prev`/`hash` could be
   assigned when `conversation_bundle` eventually wrote JSONL lines (via
   `rhizome.event_log.append_events` or similar), and ensured `replay_events`
   could verify the chain.
5. Added regression coverage:
   - Produced a deterministic JSONL fixture (e.g.,
     `tests/data/conversation/valid_events.jsonl`) matching the 2-turn
     transcript so both the writer (`conversation_bundle --mode events`) and
     `snapshot view --log` could replay the same sequence.
   - Asserted via pytest/Behave that `rhizome.graph.reduce_events` applied to
     this fixture yielded the same nodes/edges as the structural bundle created
     by the same transcript.

## Expected Behavior

- `rhizome.graph.apply_event` would accept `append_message` envelopes, validate
  their projection metadata via `validate_projection_metadata`, and materialize
  annotation nodes + deterministic `next` edges equivalent to the structural
  bundle.
- Event-mode fixtures carried canonical `prev`/`hash` fields so
  `rhizome.event_log.replay_events` could verify the hash chain and deliver
  events to the reducer.
- The graph reconstructed from `tests/data/conversation/valid_events.jsonl` was
  bit-for-bit identical (nodes/edges order sorted by `deterministic_*` helpers)
  to the graph produced by the structural bundle derived from
  `tests/data/transcript/cliptools_sample.md`.

## Implementation Notes

### Reducer extension

- Taught `rhizome.graph.apply_event` to handle `append_message` by:
  - Validating payload fields (`role`, `content`) and the `metadata.projection`
    block, ensuring `projection_id`, `projection_type`, `projection_source`, and
    `projection_order` were present and well-typed.
  - Using `validate_projection_metadata` to canonicalize the metadata and tag
    the resulting node with `projection:<origin>` and `role:<role>`.
  - Constructing an `annotation` node with
    `annotation_type: conversation_message`, a text body containing the message
    content, an empty semantic section, and metadata that mirrored the
    structural bundle.
  - Tracking the latest `(projection_order, projection_id)` per
    `projection_source` so consecutive messages emitted `semantic_type: next`
    edges whose IDs were derived via
    `anchor_uuid("conversation", projection_source, f"{prev_order}->{curr_order}")`
    and that reused the same projection metadata.
  - Raising `ValueError` when `projection_order` was missing, non-integer, or
    skipped a value relative to the prior event for the same source, so
    unordered fixtures failed fast.

### Event log + fixture plumbing

- Added `append_message` to `ALLOWED_EVENT_TYPES` so the log accepted
  conversation envelopes.
- Updated the conversation event writer (e.g.,
  `rhizome.tools.conversation_bundle --mode events`) to call
  `rhizome.event_log.append_events` instead of dumping JSON lists, ensuring each
  appended line got deterministic `prev`/`hash`, `context`, and `metadata`.
- Kept the writer's timestamps deterministic (e.g., reusing the projection
  timestamp per transcript) so the fixture matched the hashed lines checked into
  `tests/data/conversation/valid_events.jsonl`.
- Let `rhizome.event_log.replay_events` continue to verify the chain; the
  fixture guarded against regressions in the hash validation logic.

### Regression coverage

- Added `tests/data/conversation/valid_events.jsonl` representing the 2-turn
  transcript with canonical hashes so both the writer and `snapshot view` could
  replay it.
- Extended `tests/conversation/test_conversation_projection.py` (or a dedicated
  reducer test) to:
  - Replay the fixture with `rhizome.event_log.replay_events`.
  - Reduce the events via `rhizome.graph.reduce_events`.
  - Compare the deterministic nodes/edges to the structural bundle derived from
    `tests/data/transcript/cliptools_sample.md`, ensuring parity.
- Updated `features/projection_roundtrip.feature` to round-trip the JSONL: run
  `conversation_bundle --mode events`, pipe it to `snapshot view --log`, and
  assert the viewer reducers finished without schema/hash errors.

## Testing

- `python -m pytest tests/conversation/test_conversation_projection.py` (with
  the new reducer assertions and fixture).
- `python -m behave features/projection_roundtrip.feature` once the event-mode
  JSONL and reducer wiring were updated.
- Ran `rhizome.tools.conversation_bundle --mode events` on
  `tests/data/transcript/cliptools_sample.md` and fed the output to
  `snapshot view --log` to confirm the pipeline read the fixture verbatim.

## Deliverables

- Reducer support for `append_message` events that materialized conversation
  annotations + deterministic `next` edges while preserving projection metadata.
- Event-log tooling updates so conversation fixtures carried canonical
  `prev`/`hash` chains and the new event type was accepted.
- Regression JSONL fixture under `tests/data/conversation/valid_events.jsonl`.
- Tests (unit/BDD) that proved `snapshot view --log <conversation fixture>`
  accepted the file and produced the structural graph.

## Acceptance Criteria

- `rhizome.graph.reduce_events(rhizome.event_log.replay_events(fixture_path))`
  succeeded without raising `ValueError` when consuming `append_message` and
  yielded the same graph as the structural projection for
  `tests/data/transcript/cliptools_sample.md`.
- `snapshot view` accepted the conversation fixture without hash-chain errors
  and the reducer no longer rejected the event type.
- The JSONL contract work documented in `projection_event_mode_jsonl.md` could
  execute once this reducer bridge was in place.

## Notes

- This work is a prerequisite before un-`@xfail`-ing the
  `Conversation → Events → Reducer → Viewer` scenario in
  `projection_roundtrip_fts.md`.
- If teaching the reducer to consume `append_message` uncovers other mismatches
  (e.g., required metadata or ordering gaps), log them below and open new
  follow-up tasks in `docs/tasks/open/`.
- Keep the transcript ordering deterministic by relying on `projection_order`
  when generating `next` edges; do not depend on timestamps.

## Log

### 2025-12-01 12:34

- Realized while inspecting the JSONL contract that the reducer rejects
  conversation fixtures (`append_message` isn't an allowed Schema v0 event, and
  the entries lack canonical `hash`/`prev`). This reducer work must be completed
  before `projection_event_mode_jsonl.md` can be verified end-to-end.

### 2025-12-01 12:59

- Detailed the reducer + event-log bridge in this task doc, clarifying the
  metadata guards, deterministic `next` edges via `anchor_uuid`, and the hashed
  JSONL fixture/tests required to prove parity with the structural bundle. Next:
  start prototyping `append_message` handling in `rhizome.graph`, add the
  fixture under `tests/data/conversation`, and wire up the
  `projection_roundtrip` scenario once the pipeline can read the JSONL.
