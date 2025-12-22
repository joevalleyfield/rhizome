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


def test_semantic_gate_allows_contains_for_sections() -> None:
    selection = build_outline_selection("resp", _root(), "heading:tail")
    assert selection.entries == []

    selection = build_outline_selection("resp", _root(), "heading?:tail")
    assert selection.entries[0].payload == "Details"


def test_semantic_gate_allows_contains_for_items() -> None:
    selection = build_outline_selection("resp", _root(), "paragraph:line")
    assert selection.entries == []

    selection = build_outline_selection("resp", _root(), "paragraph?:line")
    assert len(selection.entries) == 1
    assert selection.entries[0].payload == "Intro line"
