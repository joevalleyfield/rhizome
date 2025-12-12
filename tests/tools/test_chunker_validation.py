import pytest

from rhizome.tools import chunker
from rhizome.tools.chunker import Chunk, ChunkReason


def _mk_chunk(chunk_id: str, start: int, end: int, role=None) -> Chunk:
    return Chunk(
        chunk_id=chunk_id,
        start=start,
        end=end,
        text="x",
        semantic_role=role,
        reasons=[ChunkReason(reason_kind="heuristic", source="heuristic", rule_id="blank_line_split", label=None, start=start, end=end)],
    )


def test_validate_chunks_allows_overlap_with_distinct_roles():
    section = _mk_chunk("a", 0, 10, role={"kind": "section"})
    callout = _mk_chunk("b", 5, 12, role={"kind": "callout"})

    chunker.validate_chunks([section, callout])  # should not raise


def test_validate_chunks_rejects_overlap_with_same_role():
    first = _mk_chunk("a", 0, 10, role={"kind": "section"})
    second = _mk_chunk("b", 5, 12, role={"kind": "section"})

    with pytest.raises(ValueError):
        chunker.validate_chunks([first, second])


def test_validate_chunks_rejects_chunk_id_reuse():
    first = _mk_chunk("dup", 0, 10, role={"kind": "section"})
    second = _mk_chunk("dup", 0, 12, role={"kind": "section"})

    with pytest.raises(ValueError):
        chunker.validate_chunks([first, second])
