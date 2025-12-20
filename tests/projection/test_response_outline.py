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
    sections = build_response_outline("resp-1", text)

    assert [section.title for section in sections] == ["Setup"]
    assert [child.title for child in sections[0].children] == ["Details"]
    assert [(item.item_type, item.content) for item in sections[0].items] == [
        ("prose", "First line. Second paragraph."),
        ("code", "bash: $ echo hi"),
    ]
    assert sections[0].items[1].labels == ["example"]
    assert [(item.item_type, item.content) for item in sections[0].children[0].items] == [
        ("list", "item one"),
        ("prose", "Paragraph."),
    ]


def test_response_outline_nests_sections_by_heading_level() -> None:
    text = (
        "# One\n"
        "Intro.\n\n"
        "## Two\n"
        "Details.\n\n"
        "### Three\n"
        "More.\n"
    )

    sections = build_response_outline("resp-1", text)

    assert [section.title for section in sections] == ["One"]
    assert [child.title for child in sections[0].children] == ["Two"]
    assert [child.title for child in sections[0].children[0].children] == ["Three"]
