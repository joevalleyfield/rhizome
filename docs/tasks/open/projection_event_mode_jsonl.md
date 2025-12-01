# Event-mode Projection JSONL Fixes

**Status:** Open  
**Tags:** projection, events, jsonl

---

## Summary

- Event-mode conversation projections currently emit malformed JSONL, so the reducer/`snapshot view` pipeline cannot finish validation and the Behave scenario stays `@xfail`.
- Writing/reading needs a deterministic newline-delimited contract so the downstream reducer can consume fixtures produced by `conversation_bundle --mode events` without ad-hoc parsing or schema rejections.
- This task formally documents the contract, adds a regression fixture and Behave coverage, and outfits the CLI/reducer bundle so the event-mode round-trip can land.

## Background

- `conversation_bundle --mode events` serializes each event, but the current helper interleaves commas or stray whitespace that the reducer rejects before it ever reaches `schema/conversation-projection.md`.
- `snapshot view` expects one JSON object per line, with every object quoting/escaping according to the schema. Without alignment, the `Conversation → Events → Reducer → Viewer` scenario cannot prove parity with structural projection.
- Stabilizing the JSONL contract unlocks the Behave scenario, ensures downstream tests are faithful, and makes future replay fixtures reusable.

## Dependencies

- `schema/conversation-projection.md` (defines expected fields and identity traces)
- `features/projection_roundtrip.feature` (BDD scenario that should run without `@xfail`)
- `src/tools/conversation_bundle.py` (event-mode serializer)
- `src/cli/snapshot.py` (reducer/View entry point and parsing hooks)
- `tests/data/conversation/valid_events.jsonl` (regression fixture location)

## Scope

1. Audit `conversation_bundle` plus any shared JSON/JSONL helpers to guarantee each event line is a standalone JSON object with no trailing commas, consistent quoting, and the required projection fields (`@type`, `id`, `payload`, etc.).
2. Confirm `snapshot view` and its reducer pipeline parse the event-mode JSONL output as-is, with no extra trimming, `json.loads` hacks, or second-pass sanitizers.
3. Author a lightweight fixture under `tests/data/conversation/valid_events.jsonl` representing the two-turn transcript so the writer/reducer contract can be exercised in both unit tests and Behave scenarios.
4. Extend `features/projection_roundtrip.feature` with steps that drive the writer, shuffle its JSONL into `snapshot view`, and assert both serialization and parsing succeed without schema errors.

## Deliverables

- Rectified JSONL writer that emits two newline-delimited objects for the 2-turn fixture.
- Reducer/`snapshot view` parsing that consumes the fixture without syntax errors or schema rejections.
- Regression fixture stored under `tests/data/conversation/valid_events.jsonl`.
- Behave coverage that runs the end-to-end projection round-trip once the contract is stable.

## Acceptance Criteria

- `conversation_bundle --mode events` outputs two valid JSON lines for the 2-turn fixture, each representing a single event object.
- `snapshot view` ingests that JSONL file without noise and the schema validator reports success.
- The conversation projection scenario in `features/projection_roundtrip.feature` can be un-`@xfail` once the writer and reducer share the same format.
- The regression fixture is checked into `tests/data/conversation` and Behave steps exercise it every time the projection round-trip feature runs.

## Notes

- This is the prerequisite that lets future Behave scenarios assert viewer output deterministically.
- If JSONL changes trigger new mismatches, log them here and create follow-up tasks under `docs/tasks/open/`.

## Log

### 2025-12-01 12:26
- Event-mode conversation projection currently emits malformed JSONL and `snapshot view` rejects the fixture, so the corresponding round-trip scenario stays `@xfail` until the writer and reducer accept the same newline-delimited format.

### 2025-12-01 12:33
- Documented the event-mode JSONL contract, dependencies, and deliverables so future work can focus on reconciling `conversation_bundle` and `snapshot view`.

### 2025-12-01 12:34
- While validating the `Conversation → Events → Reducer → Viewer` flow I noticed that `snapshot view` replays the JSONL via `rhizome.event_log.replay_events` and `graph.reduce_events`, but the reducer does not recognize `append_message` events (it raises `ValueError: unsupported event type for reducer`). In addition, those events lack canonical `hash`/`prev` values so they fail the log integrity checks. The JSONL contract alone cannot be stabilized until we give the reducer a way to consume conversation event fixtures.
- Next: plan and implement a conversation-specific reducer or event translation so `snapshot view` can build the conversation graph; documented this dependency in `docs/tasks/open/conversation_event_reducer.md` before stopping work on this task.
