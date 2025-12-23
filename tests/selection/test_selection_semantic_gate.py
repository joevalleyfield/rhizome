from __future__ import annotations

from rhizome.projection.response_outline import OutlineNode
from rhizome.selection import build_outline_selection


def _root() -> OutlineNode:
    setup = OutlineNode(
        kind="section",
        level=1,
        children=[
            OutlineNode(kind="heading", payload="Setup"),
            OutlineNode(kind="paragraph", payload="Intro line"),
            OutlineNode(kind="codeblock", payload="Run it"),
        ],
    )
    details = OutlineNode(
        kind="section",
        level=1,
        children=[
            OutlineNode(kind="heading", payload="Details"),
            OutlineNode(kind="list", children=[OutlineNode(kind="list_item", payload="Item one")]),
            OutlineNode(kind="paragraph", payload="Follow up"),
        ],
    )
    return OutlineNode(kind="section", level=0, children=[setup, details])


def test_payload_predicate_allows_substring_for_sections() -> None:
    selection = build_outline_selection("resp", _root(), "//heading[content ~= \"tail\"]")
    assert selection.entries[0].payload == "Details"


def test_payload_predicate_allows_regex_flags() -> None:
    selection = build_outline_selection("resp", _root(), "//heading[content ~= /details/]")
    assert selection.entries == []

    selection = build_outline_selection("resp", _root(), "//heading[content ~= /details/i]")
    assert selection.entries[0].payload == "Details"


def test_payload_predicate_allows_substring_for_items() -> None:
    selection = build_outline_selection("resp", _root(), "//paragraph[content ~= \"line\"]")
    assert len(selection.entries) == 1
    assert selection.entries[0].payload == "Intro line"
