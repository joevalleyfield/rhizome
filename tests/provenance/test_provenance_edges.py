from __future__ import annotations

import pytest

from rhizome.graph import GraphEdge
from rhizome.provenance import PROVENANCE_EDGE_ROLES, is_provenance_edge, provenance_roles, validate_provenance_role


def test_is_provenance_edge_filters_edges() -> None:
    edge = GraphEdge(
        id="prov-1",
        type="annotation",
        from_id="annotation:note",
        to_id="def:target",
        role="annotates",
    )
    assert is_provenance_edge(edge)

    missing_role = GraphEdge(
        id="prov-2",
        type="annotation",
        from_id="annotation:note",
        to_id="def:target",
        role=None,
    )
    assert not is_provenance_edge(missing_role)

    wrong_type = GraphEdge(
        id="prov-3",
        type="semantic",
        from_id="annotation:note",
        to_id="def:target",
        role="annotates",
    )
    assert not is_provenance_edge(wrong_type)


def test_validate_provenance_role_accepts_known_roles() -> None:
    for role in PROVENANCE_EDGE_ROLES:
        assert validate_provenance_role(role) == role


def test_validate_provenance_role_rejects_unknown() -> None:
    with pytest.raises(ValueError):
        validate_provenance_role("section")

    with pytest.raises(ValueError):
        validate_provenance_role(None)

    with pytest.raises(ValueError):
        validate_provenance_role("  ")


def test_provenance_roles_matches_enum() -> None:
    assert set(provenance_roles()) == PROVENANCE_EDGE_ROLES
