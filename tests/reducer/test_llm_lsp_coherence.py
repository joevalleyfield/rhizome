import json
from pathlib import Path

from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, apply_event


def test_llm_rewrite_chunk_replaced_payload():
    graph = BackboneGraph()
    fixture = json.loads(
        Path("tests/data/llm_rewrite/sample_task_doc_llm_rewrite.json").read_text(encoding="utf-8")
    )[0]

    event = EventLogEntry(
        id="evt-llm-1",
        ts="2024-01-01T00:00:00Z",
        type=fixture["rewrite_event"]["type"],
        actor=None,
        context=None,
        metadata=None,
        prev=None,
        hash="",
        payload=fixture["rewrite_event"]["payload"],
        source_path=None,
        line_number=None,
    )

    apply_event(graph, event)

    doc_key = (fixture["doc_identity"], fixture["projection_origin"])
    assert doc_key in graph.chunks_by_doc
    chunk = graph.chunks_by_doc[doc_key][0]
    assert chunk.semantic_role and chunk.semantic_role.get("kind") == "section"
    assert chunk.reasons[0].reason_kind == "rewrite"
    assert chunk.reasons[0].provenance.get("tool") == "llm"
