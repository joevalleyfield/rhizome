from __future__ import annotations

import pytest

from rhizome.projection.response_outline import OutlineNode
from rhizome.selection import build_outline_selection


def _root() -> OutlineNode:
    setup = OutlineNode(
        kind="section",
        level=1,
        children=[
            OutlineNode(kind="heading", payload="Setup"),
            OutlineNode(kind="paragraph", payload="Intro"),
            OutlineNode(kind="codeblock", payload="Run it"),
        ],
    )
    details = OutlineNode(
        kind="section",
        level=1,
        children=[
            OutlineNode(kind="heading", payload="Details"),
            OutlineNode(
                kind="list",
                children=[OutlineNode(kind="list_item", payload="Item one")],
            ),
            OutlineNode(kind="paragraph", payload="1"),
        ],
    )
    return OutlineNode(kind="section", level=0, children=[setup, details])


def test_empty_section_selection_is_success() -> None:
    selection = build_outline_selection("resp", _root(), "//heading[content ~= \"Missing\"]")

    assert selection.entries == []


def test_empty_item_selection_is_success() -> None:
    selection = build_outline_selection("resp", _root(), "//paragraph[content ~= \"Missing\"]")

    assert selection.entries == []


def test_unknown_kind_errors() -> None:
    with pytest.raises(ValueError, match="unknown selection kind"):
        build_outline_selection("resp", _root(), "widget")


def test_unknown_surface_errors() -> None:
    with pytest.raises(ValueError, match="unknown selection surface"):
        build_outline_selection("resp", _root(), "widget:section[1]")


def test_outline_surface_prefix_is_accepted() -> None:
    selection = build_outline_selection("resp", _root(), "outline://heading[1]")

    assert selection.entries[0].payload == "Setup"


def test_index_precedence_over_label_match() -> None:
    root = OutlineNode(
        kind="section",
        level=0,
        children=[
            OutlineNode(
                kind="section",
                level=1,
                children=[
                    OutlineNode(kind="heading", payload="Only"),
                    OutlineNode(kind="paragraph", payload="first"),
                    OutlineNode(kind="paragraph", payload="1"),
                ],
            )
        ],
    )
    selection = build_outline_selection("resp", root, "section[1]/paragraph[1]")

    assert selection.entries[0].payload == "first"


def test_section_selection_includes_items() -> None:
    selection = build_outline_selection("resp", _root(), "section[1]")

    assert selection.entries[0].kind == "section"
