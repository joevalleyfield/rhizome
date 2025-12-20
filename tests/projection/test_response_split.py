from __future__ import annotations

from rhizome.projection.response_split import build_response_parts


def test_response_split_decomposes_blocks() -> None:
    text = """Intro line.\n\n- item one\n- item two\n\n```python\nprint('hi')\n```\n\nFinal paragraph.\n"""
    parts = build_response_parts("resp-1", text)

    assert [part.part_type for part in parts] == ["prose", "list", "code", "prose"]
    assert parts[0].content == "Intro line.\n"
    assert parts[1].content == "- item one\n- item two\n"
    assert parts[2].content == "```python\nprint('hi')\n```\n"
    assert parts[3].content == "Final paragraph.\n"
    assert all(part.source_response_id == "resp-1" for part in parts)
