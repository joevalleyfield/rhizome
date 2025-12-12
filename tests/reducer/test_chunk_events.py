import json
from pathlib import Path

import pytest

from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, apply_event


def _event_from_chunk(doc: str, origin: str, chunk: dict, idx: int) -> EventLogEntry:
    return EventLogEntry(
        id=f"evt-{idx}",
        ts="2024-01-01T00:00:00Z",
        type="chunk_created",
        actor=None,
        context=None,
        metadata=None,
        prev=None,
        hash="",
        payload={
            "doc_identity": doc,
            "projection_origin": origin,
            "chunk": chunk,
        },
        source_path=None,
        line_number=None,
    )


def test_chunk_created_enforces_overlap_rule():
    graph = BackboneGraph()
    doc = "sample_task_doc.md"
    origin = "markdown"
    chunks = [
        {
            "chunk_id": "c1",
            "start": 0,
            "end": 10,
            "text": "abcdef",
            "semantic_role": {"kind": "section"},
            "reasons": [
                {
                    "reason_kind": "heuristic",
                    "source": "heuristic",
                    "rule_id": "blank_line_split",
                    "range": {"start": 0, "end": 10},
                }
            ],
        },
        {
            "chunk_id": "c2",
            "start": 5,
            "end": 12,
            "text": "ghijkl",
            "semantic_role": {"kind": "section"},
            "reasons": [
                {
                    "reason_kind": "heuristic",
                    "source": "heuristic",
                    "rule_id": "blank_line_split",
                    "range": {"start": 5, "end": 12},
                }
            ],
        },
    ]
    events = [_event_from_chunk(doc, origin, chunk, idx) for idx, chunk in enumerate(chunks)]

    apply_event(graph, events[0])
    with pytest.raises(ValueError):
        apply_event(graph, events[1])


def test_chunk_created_accepts_distinct_role_overlap():
    graph = BackboneGraph()
    doc = "sample_task_doc.md"
    origin = "markdown"
    chunks = [
        {
            "chunk_id": "c1",
            "start": 0,
            "end": 10,
            "text": "abcdef",
            "semantic_role": {"kind": "section"},
            "reasons": [
                {
                    "reason_kind": "heuristic",
                    "source": "heuristic",
                    "rule_id": "blank_line_split",
                    "range": {"start": 0, "end": 10},
                }
            ],
        },
        {
            "chunk_id": "c2",
            "start": 5,
            "end": 12,
            "text": "ghijkl",
            "semantic_role": {"kind": "callout"},
            "reasons": [
                {
                    "reason_kind": "heuristic",
                    "source": "heuristic",
                    "rule_id": "blank_line_split",
                    "range": {"start": 5, "end": 12},
                }
            ],
        },
    ]
    events = [_event_from_chunk(doc, origin, chunk, idx) for idx, chunk in enumerate(chunks)]

    apply_event(graph, events[0])
    apply_event(graph, events[1])  # should not raise


def test_chunk_created_from_fixture_matches_ids():
    graph = BackboneGraph()
    fixture_path = Path("tests/data/chunks/sample_task_doc_symbols.json")
    data = json.loads(fixture_path.read_text(encoding="utf-8"))
    doc = data[0]["file"]
    origin = "markdown"
    chunks = data[0]["chunks"]
    events = [_event_from_chunk(doc, origin, chunk, idx) for idx, chunk in enumerate(chunks)]

    for evt in events:
        apply_event(graph, evt)

    doc_key = (doc, origin)
    assert doc_key in graph.chunks_by_doc
    chunk_ids = [c.chunk_id for c in graph.chunks_by_doc[doc_key]]
    expected = [c["chunk_id"] for c in chunks]
    assert chunk_ids == expected


def test_chunk_replaced_enforces_lineage_and_overlap():
    graph = BackboneGraph()
    fixture = json.loads(Path("tests/data/chunks/sample_split_join_lineage.json").read_text(encoding="utf-8"))[0]
    doc = fixture["doc"]
    origin = fixture["projection_origin"]

    def emit(chunk_dict: dict, idx: int, etype: str = "chunk_replaced"):
        return EventLogEntry(
            id=f"evt-{idx}",
            ts="2024-01-01T00:00:00Z",
            type=etype,
            actor=None,
            context=None,
            metadata=None,
            prev=None,
            hash="",
            payload={
                "doc_identity": doc,
                "projection_origin": origin,
                "chunk": chunk_dict,
            },
            source_path=None,
            line_number=None,
        )

    events = [emit(ch, idx, "chunk_replaced") for idx, ch in enumerate(fixture["split"] + fixture["join"])]

    for evt in events:
        apply_event(graph, evt)

    doc_key = (doc, origin)
    assert doc_key in graph.chunks_by_doc
    chunk_ids = [c.chunk_id for c in graph.chunks_by_doc[doc_key]]
    expected = [c["chunk_id"] for c in fixture["split"] + fixture["join"]]
    assert chunk_ids == expected


def test_chunk_replaced_rejects_chunk_id_reuse():
    graph = BackboneGraph()
    doc = "sample_task_doc.md"
    origin = "markdown"
    chunk = {
        "chunk_id": "dup",
        "start": 0,
        "end": 10,
        "text": "abcdef",
        "semantic_role": {"kind": "section"},
        "reasons": [
            {
                "reason_kind": "heuristic",
                "source": "heuristic",
                "rule_id": "blank_line_split",
                "range": {"start": 0, "end": 10},
            }
        ],
    }
    evt1 = _event_from_chunk(doc, origin, chunk, 0)
    evt2 = _event_from_chunk(doc, origin, {**chunk, "end": 12}, 1)

    apply_event(graph, evt1)
    with pytest.raises(ValueError):
        apply_event(graph, evt2)
