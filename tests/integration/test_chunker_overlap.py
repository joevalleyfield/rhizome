from pathlib import Path
import json

from rhizome.tools import chunker


def test_overlapping_semantic_roles_with_provided_spans():
    text = Path("tests/data/sample_overlap.md").read_text(encoding="utf-8")
    spans_section = [(0, len(text))]
    spans_callout = [(7, 20)]

    section_chunks = chunker.segment_text(
        text,
        doc_identity="sample_overlap.md",
        projection_origin="markdown",
        preferred_spans=spans_section,
        preferred_reason={"reason_kind": "symbol", "source": "lsp", "rule_id": "Section"},
        preferred_role={"kind": "section", "scope": "markdown"},
    )
    callout_chunks = chunker.segment_text(
        text,
        doc_identity="sample_overlap.md",
        projection_origin="markdown",
        preferred_spans=spans_callout,
        preferred_reason={"reason_kind": "manual", "source": "user", "rule_id": "callout"},
        preferred_role={"kind": "callout", "scope": "user"},
    )

    all_chunks = [*section_chunks, *callout_chunks]
    fixture = json.loads(Path("tests/data/chunks/sample_overlap_semantic_roles.json").read_text(encoding="utf-8"))[0]["chunks"]

    assert {c.semantic_role.get("kind") for c in all_chunks} == {"section", "callout"}
    # spans intentionally overlap; ensure they are preserved with distinct roles
    assert all_chunks[0].start < all_chunks[1].start < all_chunks[0].end

    for chunk, expect in zip(all_chunks, fixture, strict=False):
        assert chunk.chunk_id == expect["chunk_id"]
        assert chunk.semantic_role == expect["semantic_role"]
        assert chunk.reasons[0].reason_kind == expect["reasons"][0]["reason_kind"]


def test_python_folding_with_semantic_roles():
    sample_py = Path("tests/data/lsp_folding/capture_folding_sample.py")
    folding = json.loads(Path("tests/data/lsp_folding/capture_folding_sample.json").read_text(encoding="utf-8"))
    ranges = folding.get("foldingRanges", [])
    spans = chunker.spans_from_lsp_folding_ranges(sample_py.read_text(encoding="utf-8"), ranges)

    chunks = chunker.chunk_file(
        sample_py,
        doc_identity="capture_folding_sample.py",
        projection_origin="python",
        preferred_spans=spans,
        preferred_reason={"reason_kind": "folding", "source": "lsp", "rule_id": "foldingRange"},
        preferred_role={"kind": "block", "scope": "python"},
    )

    fixture = json.loads(Path("tests/data/chunks/sample_python_folding_roles.json").read_text(encoding="utf-8"))[0]["chunks"]

    assert chunks
    assert len(chunks) == len(fixture)
    assert all(chunk.semantic_role and chunk.semantic_role.get("kind") == "block" for chunk in chunks)
    for chunk, expect in zip(chunks, fixture, strict=False):
        assert chunk.chunk_id == expect["chunk_id"]
        assert chunk.reasons[0].reason_kind == expect["reasons"][0]["reason_kind"]
