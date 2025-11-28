"""Identity helper tests for projections."""

from rhizome.projection.identity import ProjectionAnchor, anchor_uuid, projection_namespace, tag_for_origin


def test_anchor_uuid_stability():
    anchor = ProjectionAnchor(origin="markdown", path="docs/foo.md", anchor="intro")
    first = anchor_uuid(*anchor.as_tuple())
    second = anchor_uuid(*anchor.as_tuple())
    assert first == second


def test_anchor_uuid_changes_with_anchor_parts():
    base = ("markdown", "docs/foo.md", "intro")
    assert anchor_uuid(*base) != anchor_uuid("markdown", "docs/foo.md", "body")
    assert anchor_uuid(*base) != anchor_uuid("markdown", "docs/bar.md", "intro")
    assert anchor_uuid(*base) != anchor_uuid("notebook", "docs/foo.md", "intro")


def test_projection_namespace_differs_by_origin():
    assert projection_namespace("markdown") != projection_namespace("notebook")


def test_tag_for_origin():
    assert tag_for_origin("markdown") == "projection:markdown"
