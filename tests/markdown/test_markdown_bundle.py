from pathlib import Path

from rhizome.markdown import parse_markdown_bundle


def test_parse_markdown_bundle_creates_nodes_edges_outline() -> None:
    md_path = Path("tests/data/markdown/simple.md")
    proposal = parse_markdown_bundle(md_path)

    bundle = proposal.bundle
    assert bundle.nodes  # includes doc + headings
    assert bundle.edges  # parent and sequence edges

    # Expect document node + H1 + 2 H2 headings
    assert len(bundle.nodes) == 4
    # doc->Title, Title->A, Title->B, A->B sequence, link A->B
    assert len(bundle.edges) == 5

    assert "frontmatter" in bundle.metadata
    assert proposal.slug_map["Section A"] == "section-a"
    assert "Section A" in proposal.outline
    assert "Section B" in proposal.toc

    assert "Section A" in proposal.outline
    assert "Section B" in proposal.toc
