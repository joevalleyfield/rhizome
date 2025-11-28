"""Markdown projection stability tests."""

from pathlib import Path

from rhizome.markdown import parse_markdown_bundle


def _ids(proposal):
    return [node["id"] for node in proposal.nodes]


def test_reprojection_stable_ids(tmp_path: Path) -> None:
    """Parsing the same markdown twice yields identical IDs."""

    md_src = Path("tests/data/markdown/simple.md").read_text(encoding="utf-8")
    md_path = tmp_path / "simple.md"
    md_path.write_text(md_src, encoding="utf-8")

    proposal1 = parse_markdown_bundle(md_path)
    proposal2 = parse_markdown_bundle(md_path)

    assert _ids(proposal1) == _ids(proposal2)
    assert proposal1.bundle.nodes == proposal2.bundle.nodes
    assert proposal1.bundle.edges == proposal2.bundle.edges


def test_reorder_preserves_ids(tmp_path: Path) -> None:
    """Reordering headings should preserve IDs and only change order metadata."""

    original_text = Path("tests/data/markdown/simple.md").read_text(encoding="utf-8")
    proj_path = tmp_path / "simple.md"

    proj_path.write_text(original_text, encoding="utf-8")
    proposal_original = parse_markdown_bundle(proj_path)

    # Reorder sections (B before A) without changing their names
    reordered_text = """---
tags: [demo]
---

# Title

## Section B

Content B

## Section A

Content A with a [link](#section-b)
"""
    proj_path.write_text(reordered_text, encoding="utf-8")
    proposal_reordered = parse_markdown_bundle(proj_path)

    assert set(_ids(proposal_original)) == set(_ids(proposal_reordered))

    # Document node order remains 0; heading orders should differ
    orders_original = {n["id"]: n["meta"]["order"]["position"] for n in proposal_original.nodes}
    orders_reordered = {n["id"]: n["meta"]["order"]["position"] for n in proposal_reordered.nodes}
    assert orders_original != orders_reordered
    # IDs (anchors) are stable even when positions change
    assert orders_original.keys() == orders_reordered.keys()
