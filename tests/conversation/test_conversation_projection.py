import uuid
from pathlib import Path

import pytest

from rhizome.conversation.projection import (
    ConversationParseError,
    parse_openai_json,
    parse_transcript,
    project_openai_json,
    project_transcript,
)
from rhizome.projection.identity import anchor_uuid


FIXTURE = Path("tests/data/transcript/cliptools_sample.md")
OPENAI_FIXTURE = Path("tests/data/conversation/openai_minimal.json")
OPENAI_BUNDLE_FIXTURE = Path("tests/data/conversation/openai_bundle.json")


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
    assert events[1]["metadata"]["projection"]["projection_order"] == 1
    assert events[1]["metadata"]["projection"]["projection_type"] == "conversation"


def test_structural_mode_emits_nodes_and_edges() -> None:
    bundle = project_transcript(FIXTURE, mode="structural")

    assert isinstance(bundle, dict)
    assert set(bundle) == {"nodes", "edges", "metadata"}
    assert bundle["metadata"]["projection_type"] == "conversation"
    nodes = bundle["nodes"]
    edges = bundle["edges"]
    assert len(nodes) == 2
    assert len(edges) == 1

    first_node = nodes[0]
    assert first_node["type"] == "annotation"
    assert first_node["annotation_type"] == "conversation_message"
    assert first_node["metadata"]["projection"]["projection_order"] == 0
    assert first_node["metadata"]["role"] == "user"

    semantic_edge = edges[0]
    assert semantic_edge["type"] == "semantic"
    assert semantic_edge["semantic_type"] == "next"
    assert semantic_edge["from"] == first_node["id"]



def test_preserves_non_role_headings(tmp_path: Path) -> None:
    sample = tmp_path / "sample.md"
    sample.write_text("#### You:\nHello\nConcretely:\nUse a plan.\n", encoding="utf-8")

    messages = parse_transcript(sample)

    assert len(messages) == 1
    assert messages[0].role == "user"
    assert "Concretely:" in messages[0].content


def test_parses_openai_json_export() -> None:
    messages = parse_openai_json(OPENAI_FIXTURE)

    assert [m.role for m in messages] == ["user", "assistant"]
    assert messages[0].content == "Hello"
    assert messages[1].content == "Hi there"


def test_openai_json_invalid_payload(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text("{", encoding="utf-8")

    with pytest.raises(ConversationParseError) as excinfo:
        parse_openai_json(bad)

    assert bad.as_posix() in str(excinfo.value)


def test_openai_json_reports_pointer_on_shape_error(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text('[{"id":"conv","current_node":"x"}]', encoding="utf-8")

    with pytest.raises(ConversationParseError) as excinfo:
        parse_openai_json(bad)

    assert "conversation[0].mapping" in str(excinfo.value)


def test_openai_json_bundle_emits_events_per_conversation() -> None:
    events = project_openai_json(OPENAI_BUNDLE_FIXTURE, mode="events")

    assert len(events) == 4
    contexts = {event["context"] for event in events}
    assert len(contexts) == 2
