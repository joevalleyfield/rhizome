from __future__ import annotations

from rhizome.projection.response_outline import build_response_outline


def test_response_outline_groups_and_highlights() -> None:
    text = (
        "# Setup\n"
        "First line.\n\n"
        "Second paragraph.\n\n"
        "```bash\n"
        "$ echo hi\n"
        "```\n\n"
        "## Details\n"
        "- item one\n"
        "- item two\n\n"
        "Paragraph.\n"
    )
    root = build_response_outline("resp-1", text)

    assert root.children[0].kind == "section"
    setup = root.children[0]
    assert setup.children[0].kind == "heading"
    assert setup.children[0].payload == "Setup"
    assert setup.children[1].kind == "paragraph"
    assert setup.children[1].payload == "First line."
    assert setup.children[2].kind == "paragraph"
    assert setup.children[2].payload == "Second paragraph."
    assert setup.children[3].kind == "codeblock"
    assert setup.children[3].payload == "bash: $ echo hi"
    details = setup.children[4]
    assert details.kind == "section"
    assert details.children[0].payload == "Details"
    assert details.children[1].kind == "list"
    assert [item.payload for item in details.children[1].children] == ["item one", "item two"]
    assert details.children[2].kind == "paragraph"
    assert details.children[2].payload == "Paragraph."


def test_response_outline_nests_sections_by_heading_level() -> None:
    text = (
        "# One\n"
        "Intro.\n\n"
        "## Two\n"
        "Details.\n\n"
        "### Three\n"
        "More.\n"
    )

    root = build_response_outline("resp-1", text)

    assert root.children[0].children[0].payload == "One"
    assert root.children[0].children[1].kind == "paragraph"
    assert root.children[0].children[2].children[0].payload == "Two"
    assert root.children[0].children[2].children[1].kind == "paragraph"
    assert root.children[0].children[2].children[2].children[0].payload == "Three"
