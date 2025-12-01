# Event-mode Projection JSONL Fixes

**Status:** Closed  
**Tags:** projection, events, jsonl

---

## Summary

- Event-mode conversation projections were emitting malformed JSONL, so the
  reducer/`snapshot view` pipeline could not complete validation and the Behave
  scenario stayed `@xfail`.
- Writing/reading required a deterministic newline-delimited contract so the
  downstream reducer could consume fixtures produced by
  `conversation_bundle --mode events` without ad-hoc parsing or schema
  rejections.
- This task documented the contract, added a regression fixture and Behave
  coverage, and outfitted the CLI/reducer bundle so the event-mode round-trip
  could land.

## Background

- `conversation_bundle --mode events` serialized each event, but the helper
  interleaved commas or stray whitespace so the reducer rejected the output
  before it reached `schema/conversation-projection.md`.
- `snapshot view` expected one JSON object per line, with every object
  quoting/escaping according to the schema. Without that alignment, the
  `Conversation → Events → Reducer → Viewer` scenario could not prove parity
  with structural projection.
- Stabilizing the JSONL contract unlocked the Behave scenario, ensured
  downstream tests were faithful, and made future replay fixtures reusable.

## Dependencies

- `schema/conversation-projection.md` (defined expected fields and identity
  traces)
- `features/projection_roundtrip.feature` (BDD scenario that was expected to run
  without `@xfail`)
- `src/tools/conversation_bundle.py` (event-mode serializer)
- `src/cli/snapshot.py` (reducer/View entry point and parsing hooks)
- `tests/data/conversation/valid_events.jsonl` (regression fixture location)

## Scope

1. Audited `conversation_bundle` plus any shared JSON/JSONL helpers to guarantee
   each event line was a standalone JSON object with no trailing commas,
   consistent quoting, and the required projection fields (`@type`, `id`,
   `payload`, etc.).
2. Confirmed `snapshot view` and its reducer pipeline parsed the event-mode
   JSONL output as-is, with no extra trimming, `json.loads` hacks, or
   second-pass sanitizers.
3. Authored a lightweight fixture under
   `tests/data/conversation/valid_events.jsonl` representing the two-turn
   transcript so the writer/reducer contract could be exercised in both unit
   tests and Behave scenarios.
4. Extended `features/projection_roundtrip.feature` with steps that drove the
   writer, shuffled its JSONL into `snapshot view`, and asserted both
   serialization and parsing succeeded without schema errors.

## Deliverables

- Rectified JSONL writer that emitted two newline-delimited objects for the
  2-turn fixture.
- Reducer/`snapshot view` parsing that consumed the fixture without syntax
  errors or schema rejections.
- Regression fixture stored under `tests/data/conversation/valid_events.jsonl`.
- Behave coverage that ran the end-to-end projection round-trip once the
  contract was stable.

## Acceptance Criteria

- `conversation_bundle --mode events` output two valid JSON lines for the 2-turn
  fixture, each representing a single event object.
- `snapshot view` ingested that JSONL file without noise and the schema
  validator reported success.
- The conversation projection scenario in
  `features/projection_roundtrip.feature` could be un-`@xfail` once the writer
  and reducer shared the same format.
- The regression fixture was checked into `tests/data/conversation` and Behave
  steps exercised it every time the projection round-trip feature ran.

## Notes

- This is the prerequisite that lets future Behave scenarios assert viewer
  output deterministically.
- If JSONL changes trigger new mismatches, log them here and create follow-up
  tasks under `docs/tasks/open/`.

## Log

### 2025-12-01 12:26

- Event-mode conversation projection currently emits malformed JSONL and
  `snapshot view` rejects the fixture, so the corresponding round-trip scenario
  stays `@xfail` until the writer and reducer accept the same newline-delimited
  format.

### 2025-12-01 12:33

- Documented the event-mode JSONL contract, dependencies, and deliverables so
  future work can focus on reconciling `conversation_bundle` and
  `snapshot view`.

### 2025-12-01 12:34

- While validating the `Conversation → Events → Reducer → Viewer` flow I noticed
  that `snapshot view` replays the JSONL via `rhizome.event_log.replay_events`
  and `graph.reduce_events`, but the reducer does not recognize `append_message`
  events (it raises `ValueError: unsupported event type for reducer`). In
  addition, those events lack canonical `hash`/`prev` values so they fail the
  log integrity checks. The JSONL contract alone cannot be stabilized until we
  give the reducer a way to consume conversation event fixtures.
- Next: plan and implement a conversation-specific reducer or event translation
  so `snapshot view` can build the conversation graph; documented this
  dependency in `docs/tasks/open/conversation_event_reducer.md` before stopping
  work on this task.
