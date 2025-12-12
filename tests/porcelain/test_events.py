from rhizome.porcelain import events


def test_chunk_edit_event_builds_payload():
    evt = events.chunk_edit_event(
        doc_identity="sample.md",
        projection_origin="markdown",
        chunk_id="c1",
        start=0,
        end=5,
        text="hello",
        semantic_role={"kind": "section", "scope": "markdown"},
        reasons=[{"reason_kind": "manual", "source": "porcelain", "rule_id": "edit", "start": 0, "end": 5}],
        actor="user@example.com",
        tool="tui",
        version="0.1.0",
    )

    assert evt["type"] == "chunk_replaced"
    assert evt["actor"] == "user@example.com"
    assert evt["metadata"]["tool"] == "tui"
    payload = evt["payload"]
    assert payload["doc_identity"] == "sample.md"
    assert payload["chunk"]["chunk_id"] == "c1"
    assert payload["chunk"]["semantic_role"]["kind"] == "section"
