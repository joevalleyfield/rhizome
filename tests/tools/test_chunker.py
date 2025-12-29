from pathlib import Path

from rhizome.tools import chunker
import json


def test_chunker_deterministic_ids_and_reassembly(tmp_path: Path):
    content = "Title\n\nBody line one.\nBody line two.\n\nTail."
    doc = tmp_path / "doc.md"
    doc.write_text(content, encoding="utf-8")

    chunks_first = chunker.chunk_file(doc, projection_origin="markdown", doc_identity="doc-id")
    chunks_second = chunker.chunk_file(doc, projection_origin="markdown", doc_identity="doc-id")

    assert len(chunks_first) == len(chunks_second) == 3
    assert [c.chunk_id for c in chunks_first] == [c.chunk_id for c in chunks_second]

    reassembled = "".join(chunk.text for chunk in chunks_first)
    assert reassembled == content.replace("\r\n", "\n").replace("\r", "\n")

    spans = [(c.start, c.end) for c in chunks_first]
    assert spans == sorted(spans)
    assert all(chunk.reasons for chunk in chunks_first)
    assert all(reason.start == chunk.start and reason.end == chunk.end for chunk in chunks_first for reason in chunk.reasons)


def test_chunker_json_format(tmp_path: Path):
    doc = tmp_path / "doc.md"
    doc.write_text("A\n\nB", encoding="utf-8")
    chunks = chunker.chunk_file(doc, doc_identity="doc-id")
    payload = [chunk.to_dict() for chunk in chunks]
    assert payload[0]["chunk_id"]
    assert payload[0]["start"] == 0
    assert payload[-1]["end"] == len("A\n\nB")
    assert payload[0]["reasons"][0]["range"]["start"] == 0
    assert payload[0]["reasons"][0]["reason_kind"] == "heuristic"
    assert payload[0]["semantic_role"] is None


def test_chunker_matches_fixture(tmp_path: Path, sample_task_doc_text: str):
    sample_md = tmp_path / "sample_task_doc.md"
    sample_md.write_text(sample_task_doc_text, encoding="utf-8")
    chunks = chunker.chunk_file(sample_md, doc_identity="sample_task_doc.md", projection_origin="markdown")

    fixture = json.loads(Path("tests/data/chunks/sample_task_doc.json").read_text(encoding="utf-8"))
    expected = fixture[0]["chunks"]
    assert len(chunks) == len(expected)
    for chunk, expect in zip(chunks, expected, strict=False):
        assert chunk.chunk_id == expect["chunk_id"]
        assert chunk.start == expect["start"]
        assert chunk.end == expect["end"]


def test_chunker_matches_symbol_fixture(tmp_path: Path, sample_task_doc_text: str, sample_task_doc_symbols: dict):
    sample_md = tmp_path / "sample_task_doc.md"
    sample_md.write_text(sample_task_doc_text, encoding="utf-8")

    spans = chunker.spans_from_lsp_document_symbols(sample_md.read_text(encoding="utf-8"), sample_task_doc_symbols["documentSymbols"])
    chunks = chunker.chunk_file(
        sample_md,
        doc_identity="sample_task_doc.md",
        projection_origin="markdown",
        preferred_spans=spans,
        preferred_reason={"reason_kind": "symbol", "source": "lsp", "rule_id": "Section"},
        preferred_role={"kind": "section", "scope": "lsp"},
    )

    fixture = json.loads(Path("tests/data/chunks/sample_task_doc_symbols.json").read_text(encoding="utf-8"))
    expected = fixture[0]["chunks"]
    assert len(chunks) == len(expected)
    for chunk, expect in zip(chunks, expected, strict=False):
        assert chunk.chunk_id == expect["chunk_id"]
        assert chunk.start == expect["start"]
        assert chunk.end == expect["end"]
        assert chunk.reasons[0].reason_kind == expect["reasons"][0]["reason_kind"]
        assert chunk.semantic_role and chunk.semantic_role.get("kind") == expect["semantic_role"]["kind"]


def test_chunker_overlapping_semantic_roles():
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

    assert len(all_chunks) == len(fixture) == 2
    assert {c.semantic_role.get("kind") for c in all_chunks} == {"section", "callout"}
    assert all_chunks[0].start == 0 and all_chunks[0].end == len(text)
    assert all_chunks[1].start == 7 and all_chunks[1].end == 20
    assert all_chunks[0].start < all_chunks[1].start < all_chunks[0].end

    for chunk, expect in zip(all_chunks, fixture, strict=False):
        assert chunk.chunk_id == expect["chunk_id"]
        assert chunk.semantic_role == expect["semantic_role"]
        assert chunk.reasons[0].reason_kind == expect["reasons"][0]["reason_kind"]


def test_chunker_prefers_provided_spans(tmp_path: Path):
    content = "A\n\nB\nC\n"
    doc = tmp_path / "doc.md"
    doc.write_text(content, encoding="utf-8")

    spans_path = tmp_path / "spans.json"
    spans_path.write_text(json.dumps([{"start": 0, "end": 2}, {"start": 2, "end": len(content)}]), encoding="utf-8")

    chunks_with_spans = chunker.chunk_file(
        doc,
        doc_identity="doc-id",
        projection_origin="markdown",
        preferred_spans=[(0, 2), (2, len(content))],
        preferred_reason={"reason_kind": "symbol", "source": "lsp", "rule_id": "documentSymbol"},
    )
    assert len(chunks_with_spans) == 2
    assert chunks_with_spans[0].start == 0 and chunks_with_spans[0].end == 2
    assert chunks_with_spans[1].start == 2
    assert chunks_with_spans[0].reasons[0].reason_kind == "symbol"


def test_spans_from_lsp_folding_ranges():
    text = "line0\nline1 here\nline2\n"
    ranges = [
        {"startLine": 0, "startCharacter": 0, "endLine": 1, "endCharacter": 5},
        {"startLine": 1, "startCharacter": 0, "endLine": 2, "endCharacter": 4},
    ]
    spans = chunker.spans_from_lsp_folding_ranges(text, ranges)
    assert spans == [
        (0, len("line0\nline1")),
        (len("line0\n"), len("line0\n") + len("line1 here\n") + 4),
    ]


def test_spans_from_lsp_document_symbols():
    text = "# Title\n\n## Section\n\nBody\n"
    symbols = [
        {
            "name": "Title",
            "kind": 13,  # Section
            "range": {"start": {"line": 0, "character": 0}, "end": {"line": 0, "character": 7}},
            "children": [
                {
                    "name": "Section",
                    "kind": 13,
                    "range": {"start": {"line": 2, "character": 0}, "end": {"line": 2, "character": 10}},
                }
            ],
        }
    ]
    spans = chunker.spans_from_lsp_document_symbols(text, symbols)
    assert spans
    # Should include both heading ranges and be sorted by start
    assert spans == sorted(spans, key=lambda s: (s[0], s[1]))


def test_chunker_with_folding_fixture(tmp_path: Path):
    sample_md = tmp_path / "sample_task_doc.md"
    sample_md.write_text("Title\n\nIntro\nBody line one.\nBody line two.\n\nTail.\n", encoding="utf-8")

    folding = json.loads(Path("tests/data/lsp_folding/sample_task_doc_folding.json").read_text(encoding="utf-8"))
    ranges = folding.get("foldingRanges", [])
    spans = chunker.spans_from_lsp_folding_ranges(sample_md.read_text(encoding="utf-8"), ranges)

    chunks = chunker.chunk_file(
        sample_md,
        doc_identity="sample_task_doc.md",
        projection_origin="markdown",
        preferred_spans=spans,
    )

    expected_chunks = json.loads(
        Path("tests/data/chunks/sample_task_doc_folding.json").read_text(encoding="utf-8")
    )[0]["chunks"]
    assert [c.chunk_id for c in chunks] == [c["chunk_id"] for c in expected_chunks]


def test_capture_folding_fixture_drives_spans(tmp_path: Path):
    # Use the repo-captured folding ranges (from lsp_capture CLI) against a matching Python file.
    sample_py = Path("tests/data/lsp_folding/capture_folding_sample.py")

    folding = json.loads(Path("tests/data/lsp_folding/capture_folding_sample.json").read_text(encoding="utf-8"))
    ranges = folding.get("foldingRanges", [])
    spans = chunker.spans_from_lsp_folding_ranges(sample_py.read_text(encoding="utf-8"), ranges)

    chunks = chunker.chunk_file(
        sample_py,
        doc_identity="capture_folding_sample.py",
        projection_origin="python",
        preferred_spans=spans,
    )

    # Ensure preferred spans are honored and deterministically ordered.
    assert chunks
    assert [c.start for c in chunks] == sorted([c.start for c in chunks])
    assert all(reason.reason_kind == "symbol" for c in chunks for reason in c.reasons)
