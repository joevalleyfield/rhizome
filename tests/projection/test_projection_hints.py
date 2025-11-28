"""Projection hint helper tests."""

from rhizome.projection.hints import anchor_uuid_hint


def test_anchor_uuid_hint_extracts_uuid():
    meta = {"projection_hints": {"uuid": "1234", "anchor": "a", "path": "p", "source": "markdown"}}
    assert anchor_uuid_hint(meta) == "1234"


def test_anchor_uuid_hint_handles_missing():
    assert anchor_uuid_hint({"projection_hints": {}}) is None
    assert anchor_uuid_hint({}) is None
