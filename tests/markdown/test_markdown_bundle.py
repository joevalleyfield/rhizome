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


def test_parse_markdown_bundle_handles_nested_headings() -> None:
    md_path = Path("tests/data/markdown/multi_level.md")
    proposal = parse_markdown_bundle(md_path)

    # Document node + H1 + H2 + H3 + another H2
    assert len(proposal.bundle.nodes) == 5
    # Section edges: doc->H1, doc->H2 (Section Two), H1->H3; sequence edges between H2 siblings
    section_edges = [e for e in proposal.edges if e.get("role") == "section"]
    assert len(section_edges) >= 3
    next_edges = [e for e in proposal.edges if e.get("role") == "next"]
    assert next_edges, "expected sequence edges between sibling sections"
    # Nested detail should be under Section One
    parent_edges = [e for e in section_edges if e["to"] == "nested-detail"]
    assert parent_edges and parent_edges[0]["from"] == "section-one"
    assert "Nested Detail" in proposal.outline
