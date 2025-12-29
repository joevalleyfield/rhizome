"""Source-tree projection tests (work backward from behaviors)."""

from __future__ import annotations

from pathlib import Path
import shutil
from typing import Iterable, List

import pytest

import json
from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, GraphEdge, reduce_events
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection, dump_node, load_node
from rhizome.projection.identity import anchor_uuid
from rhizome.projection.source_tree import ORIGIN, classify_source_tree_path, plan_source_tree_changes
from rhizome.projection.source_tree_carrier import materialize_source_tree_carrier


TS = "2024-01-01T00:00:00Z"


def _write_node(workspace: Path, rel_path: str, *, body: str, order: dict | None = None) -> Path:
    """Materialize paired metadata + content files for a node."""

    path = workspace / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    anchor = path.name[: -len(".meta.yaml")]
    node_id = anchor_uuid("source_tree", rel_path.replace("\\", "/"), anchor)
    projection_hints = {
        "source": "source_tree",
        "path": rel_path.replace("\\", "/"),
        "anchor": anchor,
        "uuid": node_id,
    }
    node = Node(
        type="annotation",
        id=node_id,
        name=anchor,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content=""),
        meta=MetaSection(tags=["projection:source_tree"], projection_hints=projection_hints, order=order),
    )
    dump_node(node, path)
    content_path = path.with_name(f"{anchor}.content.md")
    content_path.write_text(body, encoding="utf-8")
    return path


def _write_meta_node(workspace: Path, anchor: str, *, body: str, fmt: str = "markdown") -> Path:
    """Materialize paired metadata + content files for a node."""

    meta_rel = f"nodes/{anchor}.meta.yaml"
    content_ext = ".md" if fmt == "markdown" else f".{fmt}"
    content_rel = f"nodes/{anchor}.content{content_ext}"

    meta_path = workspace / meta_rel
    content_path = workspace / content_rel
    meta_path.parent.mkdir(parents=True, exist_ok=True)

    node_id = anchor_uuid("source_tree", meta_rel, anchor)
    projection_hints = {
        "source": "source_tree",
        "path": meta_rel,
        "anchor": anchor,
        "uuid": node_id,
    }
    node = Node(
        type="annotation",
        id=node_id,
        name=anchor,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format=fmt, content=""),
        meta=MetaSection(tags=["projection:source_tree"], projection_hints=projection_hints),
    )
    dump_node(node, meta_path)
    content_path.write_text(body, encoding="utf-8")
    return meta_path


def _reduce(events: Iterable[dict]) -> BackboneGraph:
    graph = BackboneGraph()
    entries = [EventLogEntry.from_dict(evt) for evt in events]
    reduce_events(graph, entries)
    return graph


def _edge_lookup(graph: BackboneGraph, *, role: str | None = None) -> List[GraphEdge]:
    edges = list(graph.edges.values())
    if role is not None:
        edges = [e for e in edges if e.role == role]
    return edges


def test_legacy_single_file_yaml_refuses(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    nodes_dir.mkdir(parents=True, exist_ok=True)
    legacy_path = nodes_dir / "alpha.yaml"
    legacy_path.write_text("type: annotation\nbody:\n  format: markdown\n  content: Legacy\n", encoding="utf-8")

    with pytest.raises(ValueError, match="legacy single-file YAML nodes are unsupported"):
        plan_source_tree_changes(nodes_dir, canonical=BackboneGraph(), timestamp=TS)


def test_orphan_content_emits_diagnostic(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    nodes_dir.mkdir(parents=True, exist_ok=True)
    orphan_path = nodes_dir / "orphan.content.md"
    orphan_path.write_text("orphan", encoding="utf-8")

    events = plan_source_tree_changes(nodes_dir, canonical=BackboneGraph(), timestamp=TS)
    graph = _reduce(events)

    assert any(evt["type"] == "diagnostic_created" for evt in events)
    assert len(graph.diagnostics) == 1
    finding = graph.diagnostics[0]["finding"]
    assert finding["rule_id"] == "SOURCE_TREE_ORPHAN_CONTENT"
    assert finding["path"] == "nodes/orphan.content.md"

    orphan_id = anchor_uuid("source_tree", "nodes/orphan.meta.yaml", "orphan")
    assert orphan_id not in graph.nodes


def test_sentinel_emits_diagnostic(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    meta_path = _write_meta_node(workspace, "gamma", body="Gamma")
    sentinel_path = meta_path.with_name("gamma.sentinel.json")
    sentinel_path.write_text(json.dumps({"reason": "payload cannot be serialized"}), encoding="utf-8")

    events = plan_source_tree_changes(nodes_dir, canonical=BackboneGraph(), timestamp=TS)
    finding_ids = [evt["payload"]["finding"]["rule_id"] for evt in events if evt["type"] == "diagnostic_created"]
    assert "SOURCE_TREE_NONREPRESENTABLE" in finding_ids


def test_metadata_payload_tunneling_emits_diagnostic(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    nodes_dir.mkdir(parents=True, exist_ok=True)
    meta_path = nodes_dir / "alpha.meta.yaml"
    node = Node(
        type="definition",
        id="def-alpha",
        name="alpha",
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content="Payload via metadata"),
        meta=MetaSection(tags=["projection:source_tree"]),
    )
    dump_node(node, meta_path)

    events = plan_source_tree_changes(nodes_dir, canonical=BackboneGraph(), timestamp=TS)
    diagnostics = [evt["payload"]["finding"]["rule_id"] for evt in events if evt["type"] == "diagnostic_created"]
    assert "SOURCE_TREE_TUNNELING_METADATA" in diagnostics
    created = [evt for evt in events if evt["type"] == "node_created" and evt["payload"]["node"]["id"] == "def-alpha"]
    assert not created


def test_source_tree_creation_emits_nodes_and_structural_edges(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/alpha.meta.yaml", body="Alpha")
    _write_node(workspace, "nodes/beta.meta.yaml", body="Beta")

    events = plan_source_tree_changes(nodes_dir, canonical=BackboneGraph(), timestamp=TS)
    graph = _reduce(events)

    root_id = anchor_uuid("source_tree", ".", "root")
    assert root_id in graph.nodes

    alpha_path = "nodes/alpha.meta.yaml"
    beta_path = "nodes/beta.meta.yaml"
    alpha_id = anchor_uuid("source_tree", alpha_path, "alpha")
    beta_id = anchor_uuid("source_tree", beta_path, "beta")
    nodes_dir_id = anchor_uuid("source_tree", "nodes", "nodes")

    for node_id, path in ((alpha_id, alpha_path), (beta_id, beta_path)):
        assert node_id in graph.nodes
        node = graph.nodes[node_id]
        hints = node.meta.projection_hints or {}
        assert hints["source"] == "source_tree"
        assert hints["path"] == path
        assert hints["anchor"] == Path(path).name[: -len(".meta.yaml")]
        assert hints["uuid"] == node_id

    section_edges = _edge_lookup(graph, role="section")
    assert {(e.from_id, e.to_id) for e in section_edges} >= {(root_id, nodes_dir_id), (nodes_dir_id, alpha_id), (nodes_dir_id, beta_id)}
    next_edges = _edge_lookup(graph, role="next")
    assert {(e.from_id, e.to_id) for e in next_edges} == {(alpha_id, beta_id)}

    reference_edges = _edge_lookup(graph, role="references")
    assert {(e.from_id, e.to_id) for e in reference_edges} >= {(alpha_id, nodes_dir_id), (beta_id, nodes_dir_id)}
    assert any("provenance:source_tree" in e.meta.get("tags", []) if e.meta else False for e in reference_edges)


def test_source_tree_updates_emit_node_updated(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    alpha_path = _write_node(workspace, "nodes/alpha.meta.yaml", body="Alpha v1")
    _write_node(workspace, "nodes/beta.meta.yaml", body="Beta v1")

    initial_events = plan_source_tree_changes(nodes_dir, canonical=BackboneGraph(), timestamp=TS)
    canonical = _reduce(initial_events)

    content_path = alpha_path.with_name("alpha.content.md")
    content_path.write_text(content_path.read_text().replace("v1", "v2"), encoding="utf-8")

    new_events = plan_source_tree_changes(nodes_dir, canonical=canonical, timestamp=TS)
    types = [evt["type"] for evt in new_events]
    assert types == ["node_updated"]

    updated_graph = _reduce(initial_events + new_events)
    alpha_id = anchor_uuid("source_tree", "nodes/alpha.meta.yaml", "alpha")
    assert updated_graph.nodes[alpha_id].body.content == "Alpha v2"


def test_meta_and_content_pair_uses_metadata_path_and_content(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_meta_node(workspace, "alpha", body="Alpha body")

    events = plan_source_tree_changes(nodes_dir, canonical=BackboneGraph(), timestamp=TS)
    graph = _reduce(events)

    alpha_path = "nodes/alpha.meta.yaml"
    alpha_id = anchor_uuid("source_tree", alpha_path, "alpha")
    node = graph.nodes[alpha_id]
    hints = node.meta.projection_hints or {}
    assert hints["path"] == alpha_path
    assert hints["anchor"] == "alpha"
    assert hints["uuid"] == alpha_id
    assert node.body.content == "Alpha body"


def test_meta_content_changes_emit_update(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_meta_node(workspace, "alpha", body="Alpha v1")

    initial_events = plan_source_tree_changes(nodes_dir, canonical=BackboneGraph(), timestamp=TS)
    canonical = _reduce(initial_events)

    content_path = workspace / "nodes/alpha.content.md"
    content_path.write_text("Alpha v2", encoding="utf-8")

    new_events = plan_source_tree_changes(nodes_dir, canonical=canonical, timestamp=TS)
    types = [evt["type"] for evt in new_events]
    assert types == ["node_updated"]

    updated_graph = _reduce(initial_events + new_events)
    alpha_id = anchor_uuid("source_tree", "nodes/alpha.meta.yaml", "alpha")
    assert updated_graph.nodes[alpha_id].body.content == "Alpha v2"


def test_classify_source_tree_paths() -> None:
    assert classify_source_tree_path(Path("nodes/alpha.meta.yaml")) == "metadata"
    assert classify_source_tree_path(Path("nodes/alpha.content.md")) == "content"
    assert classify_source_tree_path(Path("nodes/note.txt")) == "other"


def test_source_tree_delete_emits_edge_and_node_deletes(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    alpha_path = _write_node(workspace, "nodes/alpha.meta.yaml", body="Alpha")
    beta_path = _write_node(workspace, "nodes/beta.meta.yaml", body="Beta")

    initial_events = plan_source_tree_changes(nodes_dir, canonical=BackboneGraph(), timestamp=TS)
    canonical = _reduce(initial_events)

    beta_path.unlink()
    beta_path.with_name("beta.content.md").unlink()

    delete_events = plan_source_tree_changes(nodes_dir, canonical=canonical, timestamp=TS)
    types = [evt["type"] for evt in delete_events]
    assert types[0] == "node_deleted"

    final_graph = _reduce(initial_events + delete_events)
    beta_id = anchor_uuid("source_tree", "nodes/beta.meta.yaml", "beta")
    assert beta_id not in final_graph.nodes
    for edge in final_graph.edges.values():
        assert edge.from_id != beta_id and edge.to_id != beta_id


def test_nested_directories_respect_order_hints(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/area/first.meta.yaml", body="First", order={"position": 2})
    _write_node(workspace, "nodes/area/second.meta.yaml", body="Second", order={"position": 1})

    events = plan_source_tree_changes(nodes_dir, canonical=BackboneGraph(), timestamp=TS)
    graph = _reduce(events)

    first_id = anchor_uuid("source_tree", "nodes/area/first.meta.yaml", "first")
    second_id = anchor_uuid("source_tree", "nodes/area/second.meta.yaml", "second")
    nodes_dir_id = anchor_uuid("source_tree", "nodes", "nodes")
    parent_id = anchor_uuid("source_tree", "nodes/area", "area")

    section_edges = _edge_lookup(graph, role="section")
    assert {(e.from_id, e.to_id) for e in section_edges} >= {(nodes_dir_id, parent_id), (parent_id, first_id), (parent_id, second_id)}

    next_edges = _edge_lookup(graph, role="next")
    assert {(e.from_id, e.to_id) for e in next_edges} == {(second_id, first_id)}


def test_reference_edges_emit_valid_provenance_metadata(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/alpha.meta.yaml", body="Alpha")

    events = plan_source_tree_changes(nodes_dir, canonical=BackboneGraph(), timestamp=TS)
    reference_events = [
        ev
        for ev in events
        if ev["type"] == "edge_created" and ev["payload"]["edge"].get("role") == "references"
    ]
    assert reference_events, "expected reference edges from structural plan"

    alpha_event = next(
        ev
        for ev in reference_events
        if ev["payload"]["edge"].get("meta", {}).get("path") == "nodes/alpha.meta.yaml"
    )
    edge_payload = alpha_event["payload"]["edge"]
    assert edge_payload["type"] == "annotation"
    assert edge_payload["projection"]["source"] == ORIGIN
    assert edge_payload["projection"]["path"] == "nodes/alpha.meta.yaml"
    assert edge_payload["projection"]["anchor"] == "alpha"
    assert edge_payload["projection"]["slug"] == "alpha"
    assert edge_payload["meta"] == {"tags": ["provenance:source_tree"], "path": "nodes/alpha.meta.yaml"}


def test_moves_preserve_uuid_and_emit_updates(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    alpha_path = _write_node(workspace, "nodes/alpha.meta.yaml", body="Alpha")
    alpha_content = workspace / "nodes/alpha.content.md"
    initial_events = plan_source_tree_changes(nodes_dir, canonical=BackboneGraph(), timestamp=TS)
    canonical = _reduce(initial_events)

    moved_path = workspace / "nodes/archive/renamed.meta.yaml"
    moved_path.parent.mkdir(parents=True, exist_ok=True)
    alpha_path.rename(moved_path)
    moved_content = workspace / "nodes/archive/renamed.content.md"
    alpha_content.rename(moved_content)
    node = load_node(moved_path)
    uuid = node.id
    node.name = "renamed"
    node.meta.projection_hints = {
        "source": "source_tree",
        "path": "nodes/archive/renamed.meta.yaml",
        "anchor": "renamed",
        "slug": "renamed",
        "uuid": uuid,
    }
    node.meta.tags = sorted(set(node.meta.tags) | {"projection:source_tree"})
    dump_node(node, moved_path)

    events = plan_source_tree_changes(nodes_dir, canonical=canonical, timestamp=TS)
    types = [evt["type"] for evt in events]
    created_ids = [evt["payload"]["node"]["id"] for evt in events if evt["type"] == "node_created"]
    assert uuid not in created_ids
    assert "node_deleted" not in types
    assert "node_updated" in types

    graph = _reduce(initial_events + events)
    parent_id = anchor_uuid("source_tree", "nodes/archive", "archive")
    assert parent_id in graph.nodes
    assert any(edge.role == "section" and edge.from_id == parent_id and edge.to_id == uuid for edge in graph.edges.values())


def test_carrier_materialization_preserves_node_kind(tmp_path: Path) -> None:
    if shutil.which("git") is None:
        pytest.skip("git required for carrier materialization")

    node = Node(
        type="definition",
        id="def-1234567890",
        name="Hello World",
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="text", content="hello"),
        meta=MetaSection(tags=[]),
    )
    graph = BackboneGraph()
    graph.nodes[node.id] = node

    materialize_source_tree_carrier(graph, tmp_path)
    carrier_root = tmp_path / ".rhizome" / "projections" / ORIGIN / "worktree"
    expected = carrier_root / "nodes" / "fallback" / "definition" / "hello-world-def-1234.meta.yaml"
    content_path = carrier_root / "nodes" / "fallback" / "definition" / "hello-world-def-1234.content.txt"

    assert expected.exists()
    assert content_path.read_text(encoding="utf-8") == "hello"
    materialized = load_node(expected)
    assert materialized.type == "definition"

    diagnostics = tmp_path / ".rhizome" / "projections" / ORIGIN / "diagnostics.jsonl"
    assert diagnostics.exists()
    payload = diagnostics.read_text(encoding="utf-8").strip().splitlines()
    assert payload, "expected fallback diagnostics when projection hints are absent"


def test_carrier_writes_sentinel_for_nonrepresentable_payload(tmp_path: Path) -> None:
    if shutil.which("git") is None:
        pytest.skip("git required for carrier materialization")

    node = Node(
        type="definition",
        id="def-9999999999",
        name="Binary Blob",
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="binary", content={"blob": 123}),
        meta=MetaSection(tags=[]),
    )
    graph = BackboneGraph()
    graph.nodes[node.id] = node

    materialize_source_tree_carrier(graph, tmp_path)
    carrier_root = tmp_path / ".rhizome" / "projections" / ORIGIN / "worktree"
    sentinel = carrier_root / "nodes" / "fallback" / "definition" / "binary-blob-def-9999.sentinel.json"

    assert sentinel.exists()
    payload = json.loads(sentinel.read_text(encoding="utf-8"))
    assert payload["node_id"] == node.id
    assert payload["projection_origin"] == ORIGIN


def test_carrier_rejects_absolute_projection_hint_paths(tmp_path: Path) -> None:
    if shutil.which("git") is None:
        pytest.skip("git required for carrier materialization")

    node = Node(
        type="definition",
        id="def-0000000001",
        name="Absolute Path",
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="text", content="hello"),
        meta=MetaSection(tags=[], projection_hints={"path": "/tmp/abs.meta.yaml"}),
    )
    graph = BackboneGraph()
    graph.nodes[node.id] = node

    materialize_source_tree_carrier(graph, tmp_path)
    carrier_root = tmp_path / ".rhizome" / "projections" / ORIGIN / "worktree"
    fallback = carrier_root / "nodes" / "fallback" / "definition" / "absolute-path-def-0000.meta.yaml"

    assert fallback.exists()
