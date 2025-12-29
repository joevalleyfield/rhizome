from pathlib import Path
import json

from rhizome.tools import chunker


def test_split_and_join_lineage():
    doc_path = Path("tests/data/sample_task_doc.md")
    text = doc_path.read_text(encoding="utf-8")
    fixture = json.loads(
        Path("tests/data/chunks/sample_split_join_lineage.json").read_text(encoding="utf-8")
    )[0]

    original_spans = [(c["start"], c["end"]) for c in fixture["original"]]
    original_role = fixture["original"][0]["semantic_role"]
    original = chunker.segment_text(
        text,
        doc_identity=fixture["doc"],
        projection_origin=fixture["projection_origin"],
        preferred_spans=original_spans,
        preferred_reason={"reason_kind": "symbol", "source": "lsp", "rule_id": "Section"},
        preferred_role=original_role,
    )
    assert [c.chunk_id for c in original] == [c["chunk_id"] for c in fixture["original"]]

    split_spans = [(c["start"], c["end"]) for c in fixture["split"]]
    split_roles = [c["semantic_role"] for c in fixture["split"]]
    split_chunks = []
    for span, role, expect in zip(split_spans, split_roles, fixture["split"], strict=False):
        produced = chunker.segment_text(
            text,
            doc_identity=fixture["doc"],
            projection_origin=fixture["projection_origin"],
            preferred_spans=[span],
            preferred_reason={"reason_kind": "split", "source": "projection", "rule_id": expect["reasons"][0]["rule_id"]},
            preferred_role=role,
        )
        assert produced[0].chunk_id == expect["chunk_id"]
        split_chunks.extend(produced)

    join_spans = [(c["start"], c["end"]) for c in fixture["join"]]
    join_role = fixture["join"][0]["semantic_role"]
    joined = chunker.segment_text(
        text,
        doc_identity=fixture["doc"],
        projection_origin=fixture["projection_origin"],
        preferred_spans=join_spans,
        preferred_reason={"reason_kind": "join", "source": "projection", "rule_id": "section"},
        preferred_role=join_role,
    )
    assert [c.chunk_id for c in joined] == [c["chunk_id"] for c in fixture["join"]]
    assert fixture["join"][0]["replaces"] == [c.chunk_id for c in split_chunks]
