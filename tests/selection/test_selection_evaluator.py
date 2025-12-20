from __future__ import annotations

import pytest

from rhizome.projection.response_outline import OutlineItem, OutlineSection
from rhizome.selection import build_outline_selection


def _sections() -> list[OutlineSection]:
    return [
        OutlineSection(
            title="Setup",
            level=1,
            items=[OutlineItem("prose", "Intro"), OutlineItem("code", "Run it")],
        ),
        OutlineSection(
            title="Details",
            level=1,
            items=[OutlineItem("list", "Item one"), OutlineItem("prose", "1")],
        ),
    ]


def test_empty_section_selection_is_success() -> None:
    selection = build_outline_selection("resp", _sections(), "section:Missing")

    assert selection.entries == []


def test_empty_item_selection_is_success() -> None:
    selection = build_outline_selection("resp", _sections(), "outline:Missing")

    assert selection.entries == []


def test_unknown_kind_errors() -> None:
    with pytest.raises(ValueError, match="unknown selection kind"):
        build_outline_selection("resp", _sections(), "surface:1")


def test_index_precedence_over_label_match() -> None:
    sections = [
        OutlineSection(title="Only", level=1, items=[OutlineItem("prose", "first"), OutlineItem("prose", "1")])
    ]
    selection = build_outline_selection("resp", sections, "1")

    assert selection.entries[0].item_content == "first"


def test_section_selection_includes_items() -> None:
    selection = build_outline_selection("resp", _sections(), "section:Setup")

    assert selection.entries[0].kind == "section"
    assert any(entry.kind == "item" for entry in selection.entries)
