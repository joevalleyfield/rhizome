from __future__ import annotations

from rhizome.projection.response_outline import OutlineItem, OutlineSection
from rhizome.selection import build_outline_selection


def _sections() -> list[OutlineSection]:
    return [
        OutlineSection(
            title="Setup",
            level=1,
            items=[OutlineItem("prose", "Intro line"), OutlineItem("code", "Run it")],
        ),
        OutlineSection(
            title="Details",
            level=1,
            items=[OutlineItem("list", "Item one"), OutlineItem("prose", "Follow up")],
        ),
    ]


def test_semantic_gate_allows_contains_for_sections() -> None:
    selection = build_outline_selection("resp", _sections(), "section:tail")
    assert selection.entries == []

    selection = build_outline_selection("resp", _sections(), "section?:tail")
    assert selection.entries[0].section_title == "Details"
    assert any(entry.kind == "item" for entry in selection.entries)


def test_semantic_gate_allows_contains_for_items() -> None:
    selection = build_outline_selection("resp", _sections(), "outline:line")
    assert selection.entries == []

    selection = build_outline_selection("resp", _sections(), "outline?:line")
    assert len(selection.entries) == 1
    assert selection.entries[0].item_content == "Intro line"
