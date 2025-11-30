from pathlib import Path

import pytest

from rhizome.conversation.projection import UnknownRoleError, parse_transcript, project_transcript
from rhizome.projection.identity import anchor_uuid


FIXTURE = Path("tests/data/transcript/cliptools_sample.md")


def test_parses_roles_and_preserves_content() -> None:
    messages = parse_transcript(FIXTURE)

    assert [m.role for m in messages] == ["user", "assistant"]
    assert messages[0].content.startswith(
        "The next clear step is to take a tiny snapshot of conversation and see"
    )
    assert "The path is tight" in messages[1].content


def test_uuid_stability() -> None:
    first = parse_transcript(FIXTURE)
    second = parse_transcript(FIXTURE)

    assert [m.projection_uuid for m in first] == [m.projection_uuid for m in second]
    assert all(uuid == anchor_uuid("conversation", FIXTURE.as_posix(), str(idx)) for idx, uuid in enumerate(
        [m.projection_uuid for m in first]
    ))


def test_event_mode_emits_append_messages() -> None:
    events = project_transcript(FIXTURE, mode="events")

    assert [e["type"] for e in events] == ["append_message", "append_message"]
    assert [e["payload"]["role"] for e in events] == ["user", "assistant"]
    assert events[0]["payload"]["content"].startswith("The next clear step")
    assert events[1]["metadata"]["projection"]["anchor"] == "1"


def test_structural_mode_emits_nodes_and_edges() -> None:
    events = project_transcript(FIXTURE, mode="structural")

    types = [e["type"] for e in events]
    assert types.count("node_created") == 2
    assert types.count("edge_created") == 1

    first_node = events[0]["payload"]["node"]
    assert first_node["meta"]["tags"] == ["projection:conversation", "role:user"]
    assert first_node["meta"]["projection_hints"]["anchor"] == "0"
    edge = next(e for e in events if e["type"] == "edge_created")["payload"]["edge"]
    assert edge["role"] == "next"
    assert edge["from"] == first_node["id"]


def test_rejects_unknown_roles(tmp_path: Path) -> None:
    bad = tmp_path / "bad.md"
    bad.write_text("#### Unknown:\nHello", encoding="utf-8")

    with pytest.raises(UnknownRoleError):
        parse_transcript(bad)
