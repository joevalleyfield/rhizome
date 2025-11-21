from pathlib import Path

from rhizome.event_log import append_events, replay_events


def test_append_and_replay_round_trip(tmp_path: Path) -> None:
    log_path = tmp_path / "events.jsonl"

    first_raw = {
        "id": "00000000-0000-0000-0000-000000000001",
        "ts": "2025-11-17T17:24:00Z",
        "type": "node_created",
        "actor": "test",
        "context": "session:test",
        "payload": {"node": {"id": "node-1"}},
    }

    second_raw = {
        "id": "00000000-0000-0000-0000-000000000002",
        "ts": "2025-11-17T17:25:00Z",
        "type": "meta_attached",
        "actor": "test",
        "context": "session:test",
        "payload": {"target_type": "node", "target_id": "node-1", "meta": {}},
    }

    written = append_events(log_path, [first_raw, second_raw])

    assert log_path.exists()
    assert len(written) == 2
    assert written[0].prev is None
    assert written[1].prev == written[0].hash

    replayed = list(replay_events(log_path))

    assert [e.id for e in replayed] == [first_raw["id"], second_raw["id"]]
    assert replayed[0].hash == written[0].hash
    assert replayed[1].hash == written[1].hash


def test_replay_detects_hash_chain_break(tmp_path: Path) -> None:
    log_path = tmp_path / "events.jsonl"

    # Start with a valid pair of events.
    append_events(
        log_path,
        [
            {
                "id": "00000000-0000-0000-0000-000000000010",
                "ts": "2025-11-17T17:24:00Z",
                "type": "node_created",
                "payload": {"node": {"id": "node-10"}},
            },
            {
                "id": "00000000-0000-0000-0000-000000000011",
                "ts": "2025-11-17T17:25:00Z",
                "type": "node_deleted",
                "payload": {"id": "node-10"},
            },
        ],
    )

    # Corrupt the second line's prev field.
    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    corrupted = lines[1].replace("00000000", "11111111", 1)
    log_path.write_text("\n".join([lines[0], corrupted]) + "\n", encoding="utf-8")

    try:
        list(replay_events(log_path))
    except ValueError as exc:  # pragma: no cover - exact message not critical
        # We only care that some integrity error is detected.
        assert "hash" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("expected hash integrity error to be detected")

