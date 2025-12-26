from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from rhizome.graph import GraphEdge
from rhizome.provenance import (
    PROVENANCE_EDGE_ROLES,
    ProvenanceEdgeInput,
    append_provenance_edge_event,
    build_provenance_edge_event,
    build_provenance_edge_mapping,
    is_provenance_edge,
    provenance_roles,
    validate_provenance_role,
)
from rhizome.workspace import RHIZOME_ROOT_MARKER, write_default_workspace_configuration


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


def test_build_provenance_edge_mapping_normalizes_role() -> None:
    input = ProvenanceEdgeInput(
        edge_id="prov-edge",
        from_id="annotation:note",
        to_id="node:target",
        role=" derived_from ",
        projection={"source": "markdown", "path": "doc.md", "anchor": "heading"},
        meta={"tags": ["provenance"]},
    )
    mapping = build_provenance_edge_mapping(input)
    assert mapping["role"] == "derived_from"
    assert mapping["projection"]["source"] == "markdown"
    assert mapping["meta"]["tags"] == ["provenance"]


def test_build_provenance_edge_mapping_rejects_bad_projection() -> None:
    input = ProvenanceEdgeInput(
        edge_id="prov-edge",
        from_id="annotation:note",
        to_id="node:target",
        role="annotates",
        projection={"source": 1},
    )
    with pytest.raises(ValueError):
        build_provenance_edge_mapping(input)


def test_build_provenance_edge_event_includes_payload() -> None:
    input = ProvenanceEdgeInput(
        edge_id="prov-edge",
        from_id="annotation:note",
        to_id="node:target",
        role="references",
    )
    event = build_provenance_edge_event(input, actor="user", context="ctx", ts="2025-01-01T00:00:00Z", event_id="evt-1")
    assert event["id"] == "evt-1"
    assert event["ts"] == "2025-01-01T00:00:00Z"
    assert event["type"] == "edge_created"
    assert event["payload"]["edge"]["id"] == "prov-edge"


def test_append_provenance_edge_event_writes_log(tmp_path: Path) -> None:
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
    log_path = tmp_path / "events.jsonl"
    fixture_log = Path("tests/data/events/simple_flow.jsonl")
    shutil.copy(fixture_log, log_path)
    input = ProvenanceEdgeInput(
        edge_id="prov-edge",
        from_id="ce7c795a-19b4-5adf-9d64-234683c51dad",
        to_id="8cd72752-e01a-58c1-bd51-fee58a377c81",
        role="references",
        meta={"tags": ["provenance"]},
    )
    append_provenance_edge_event(log_path, input, actor="user", context="ctx", ts="2025-01-01T00:00:00Z")
    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 6
    entry = json.loads(lines[-1])
    assert entry["type"] == "edge_created"
    assert entry["payload"]["edge"]["role"] == "references"
