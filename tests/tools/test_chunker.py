from pathlib import Path

from rhizome.tools import chunker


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


def test_chunker_json_format(tmp_path: Path):
    doc = tmp_path / "doc.md"
    doc.write_text("A\n\nB", encoding="utf-8")
    chunks = chunker.chunk_file(doc, doc_identity="doc-id")
    payload = [chunk.to_dict() for chunk in chunks]
    assert payload[0]["chunk_id"]
    assert payload[0]["start"] == 0
    assert payload[-1]["end"] == len("A\n\nB")
