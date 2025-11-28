from pathlib import Path

from rhizome.markdown import parse_markdown_bundle


def test_parse_markdown_bundle_creates_nodes_edges_outline() -> None:
    md_path = Path("tests/data/markdown/simple.md")
    proposal = parse_markdown_bundle(md_path)

    bundle = proposal.bundle
    assert bundle.nodes  # includes doc + headings
    assert bundle.edges  # parent and sequence edges
    # projection hints/tags should be present
    doc_node = next(n for n in proposal.nodes if n["meta"]["projection_hints"]["anchor"] == "document")
    assert "projection:markdown" in doc_node["meta"]["tags"]
    assert doc_node["meta"]["projection_hints"]["source"] == "markdown"
    assert doc_node["meta"]["projection_hints"]["uuid"]
    assert doc_node["meta"]["projection_hints"]["slug"]
    assert doc_node["meta"]["order"]["position"] == 0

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
    # Nested detail should be under Section One (check by projection anchor)
    anchor_by_id = {n["id"]: n["meta"]["projection_hints"]["anchor"] for n in proposal.nodes}
    parent_edges = [
        e for e in section_edges if anchor_by_id.get(e["to"]) == "nested-detail"
    ]
    assert parent_edges
    parent_anchor = anchor_by_id.get(parent_edges[0]["from"])
    assert parent_anchor == "section-one"
    assert "Nested Detail" in proposal.outline


def test_parse_markdown_bundle_handles_no_headings() -> None:
    md_path = Path("tests/data/markdown/no_headings.md")
    proposal = parse_markdown_bundle(md_path)

    # Only document node, no headings
    assert len(proposal.bundle.nodes) == 1
    assert proposal.bundle.edges == []
    assert proposal.nodes[0]["meta"]["projection_hints"]["anchor"] == "document"
    assert proposal.outline == ""
    assert proposal.toc.startswith("Table of Contents:")


def test_parse_markdown_bundle_handles_duplicate_headings() -> None:
    md_path = Path("tests/data/markdown/duplicate_headings.md")
    proposal = parse_markdown_bundle(md_path)

    ids = [node["id"] for node in proposal.nodes if node["id"] != "duplicate-headings-document"]
    # Slugging should disambiguate duplicates with suffixes.
    assert len(set(ids)) == len(ids)
    slug_counts = {slug: ids.count(slug) for slug in set(ids)}
    assert all(count == 1 for count in slug_counts.values())
    # Edges should still connect sections in order.
    section_edges = [e for e in proposal.edges if e.get("role") == "section"]
    assert len(section_edges) >= 2
