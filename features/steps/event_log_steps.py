from pathlib import Path
from typing import List

from behave import given, then, when

from rhizome.event_log import append_events, replay_events


@given("an empty event log file")
def step_empty_event_log(context) -> None:  # type: ignore[no-untyped-def]
    tmp_dir = Path(getattr(context, "tmp_dir", None) or ".behave-tmp")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    log_path = tmp_dir / "events.jsonl"
    # Ensure the file is truly empty even if a previous run left data behind.
    if log_path.exists():
        log_path.unlink()
    context.log_path = log_path  # type: ignore[attr-defined]


@when("I append two valid events to the log")
def step_append_two_events(context) -> None:  # type: ignore[no-untyped-def]
    log_path: Path = context.log_path  # type: ignore[assignment]

    first = {
        "id": "10000000-0000-0000-0000-000000000001",
        "ts": "2025-11-17T17:24:00Z",
        "type": "node_created",
        "payload": {"node": {"id": "node-a"}},
    }
    second = {
        "id": "10000000-0000-0000-0000-000000000002",
        "ts": "2025-11-17T17:25:00Z",
        "type": "meta_attached",
        "payload": {
            "target_type": "node",
            "target_id": "node-a",
            "meta": {"tag": "demo"},
        },
    }

    written = append_events(log_path, [first, second])
    context.written_ids = [e.id for e in written]  # type: ignore[attr-defined]


@then("replaying the log should yield the same events in order")
def step_replay_and_check(context) -> None:  # type: ignore[no-untyped-def]
    log_path: Path = context.log_path  # type: ignore[assignment]
    written_ids: List[str] = context.written_ids  # type: ignore[assignment]

    replayed = list(replay_events(log_path))
    replayed_ids = [e.id for e in replayed]

    assert replayed_ids == written_ids
