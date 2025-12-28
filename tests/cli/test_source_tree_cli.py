from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, deterministic_edges, deterministic_nodes, reduce_events
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection, dump_node, load_node
from rhizome.projection.frontier import ProjectionFrontier, write_projection_frontier
from rhizome.projection.identity import anchor_uuid
from rhizome.workspace import (
    ProjectionDeclaration,
    ProjectionRole,
    RHIZOME_ROOT_MARKER,
    WorkspaceConfiguration,
    write_default_workspace_configuration,
    write_workspace_configuration,
    workspace_configuration_path,
)


def _write_node(workspace: Path, rel_path: str, body: str) -> None:
    path = workspace / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    anchor = path.name[: -len(".meta.yaml")]
    node_id = anchor_uuid("source_tree", rel_path.replace("\\", "/"), anchor)
    node = Node(
        type="annotation",
        id=node_id,
        name=anchor,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content=""),
        meta=MetaSection(
            tags=["projection:source_tree"],
            projection_hints={
                "source": "source_tree",
                "path": rel_path.replace("\\", "/"),
                "anchor": anchor,
                "uuid": node_id,
            },
        ),
    )
    dump_node(node, path)
    content_path = path.with_name(f"{anchor}.content.md")
    content_path.write_text(body, encoding="utf-8")


def _graph_signature(log_path: Path) -> tuple[list[tuple[str, Node]], list[tuple[str, object]]]:
    graph = reduce_events(BackboneGraph(), replay_events(log_path))
    return deterministic_nodes(graph), deterministic_edges(graph)


def test_source_tree_cli_apply(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/alpha.meta.yaml", "Alpha")
    _write_node(workspace, "nodes/beta.meta.yaml", "Beta")

    log_path = workspace / "events.jsonl"
    proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
            "--apply",
            "--import",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr.decode("utf-8")

    graph = reduce_events(BackboneGraph(), replay_events(log_path))
    alpha_id = anchor_uuid("source_tree", "nodes/alpha.meta.yaml", "alpha")
    beta_id = anchor_uuid("source_tree", "nodes/beta.meta.yaml", "beta")
    root_id = anchor_uuid("source_tree", ".", "root")
    nodes_dir_id = anchor_uuid("source_tree", "nodes", "nodes")

    for node_id in (alpha_id, beta_id, root_id, nodes_dir_id):
        assert node_id in graph.nodes

    section_edges = {(e.from_id, e.to_id) for e in graph.edges.values() if e.role == "section"}
    assert (root_id, nodes_dir_id) in section_edges
    assert (nodes_dir_id, alpha_id) in section_edges
    assert (nodes_dir_id, beta_id) in section_edges


def test_source_tree_cli_noop(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/alpha.meta.yaml", "Alpha")

    log_path = workspace / "events.jsonl"
    first = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
            "--apply",
            "--import",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert first.returncode == 0, first.stderr.decode("utf-8")
    initial_size = log_path.read_text(encoding="utf-8")

    second = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
            "--apply",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert second.returncode == 0, second.stderr.decode("utf-8")
    assert log_path.read_text(encoding="utf-8") == initial_size


def test_source_tree_apply_parity(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/alpha.meta.yaml", "Alpha")
    _write_node(workspace, "nodes/beta.meta.yaml", "Beta")

    tool_log = workspace / "events_tool.jsonl"
    tool_proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(tool_log),
            "--apply",
            "--import",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert tool_proc.returncode == 0, tool_proc.stderr.decode("utf-8")

    porcelain_log = workspace / "events_porcelain.jsonl"
    porcelain_proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.porcelain.cli",
            "projection",
            "source-tree",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(porcelain_log),
            "--apply",
            "--import",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert porcelain_proc.returncode == 0, porcelain_proc.stderr.decode("utf-8")

    assert _graph_signature(tool_log) == _graph_signature(porcelain_log)


def test_porcelain_rename_refreshes_projection_hints(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/alpha.meta.yaml", "Alpha")

    original_uuid = anchor_uuid("source_tree", "nodes/alpha.meta.yaml", "alpha")
    proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.porcelain.cli",
            "rename",
            "alpha",
            "gamma",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(workspace / "events.jsonl"),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr

    renamed_path = nodes_dir / "gamma.meta.yaml"
    assert renamed_path.exists()
    node = load_node(renamed_path)
    hints = node.meta.projection_hints or {}
    assert hints["uuid"] == original_uuid
    assert hints["path"] == "nodes/gamma.meta.yaml"
    assert hints["anchor"] == "gamma"
    assert hints["slug"] == "gamma"
    assert "projection:source_tree" in node.meta.tags


def test_source_tree_refuses_cross_root(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/alpha.meta.yaml", "Alpha")

    external = tmp_path.parent / "external_nodes"
    external.mkdir(exist_ok=True)
    (external / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((external / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(external)
    external_nodes = external / "nodes"
    external_nodes.mkdir(parents=True, exist_ok=True)

    log_path = workspace / "events.jsonl"
    proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(external_nodes),
            "--log",
            str(log_path),
            "--apply",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        text=True,
    )
    assert proc.returncode == 1
    payload = json.loads(proc.stdout.strip())
    assert payload["status"] == "refused"
    assert payload["reason"] == "workspace_boundary"


def test_source_tree_refuses_without_workspace_declaration(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/alpha.meta.yaml", "Alpha")

    marker = workspace / RHIZOME_ROOT_MARKER
    marker.mkdir(exist_ok=True)
    (marker / "manifest.json").write_text(
        '{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8"
    )
    config_path = workspace_configuration_path(workspace)
    if config_path.exists():
        config_path.unlink()

    log_path = workspace / "events.jsonl"
    proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        text=True,
        cwd=workspace,
    )
    assert proc.returncode == 1
    payload = json.loads(proc.stdout.strip())
    assert payload["status"] == "refused"
    assert payload["reason"] == "no_workspace_declaration"


def test_source_tree_refuses_without_complete_projection(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/alpha.meta.yaml", "Alpha")
    write_workspace_configuration(
        workspace,
        WorkspaceConfiguration(
            projections=(ProjectionDeclaration(name="scratch", role=ProjectionRole.INCOMPLETE, scope="."),)
        ),
    )

    log_path = workspace / "events.jsonl"
    proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        text=True,
        cwd=workspace,
    )
    assert proc.returncode == 1
    payload = json.loads(proc.stdout.strip())
    assert payload["status"] == "refused"
    assert payload["reason"] == "no_complete_projection"


def test_source_tree_refuses_when_projection_scope_mismatch(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/alpha.meta.yaml", "Alpha")
    write_workspace_configuration(
        workspace,
        WorkspaceConfiguration(
            projections=(ProjectionDeclaration(name="source-tree", role=ProjectionRole.COMPLETE, scope="nodes"),)
        ),
    )

    log_path = workspace / "events.jsonl"
    proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        text=True,
        cwd=workspace,
    )
    assert proc.returncode == 1
    payload = json.loads(proc.stdout.strip())
    assert payload["status"] == "refused"
    assert payload["reason"] == "projection_scope_mismatch"


def test_source_tree_refuses_when_frontier_mismatch(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/alpha.meta.yaml", "Alpha")
    write_default_workspace_configuration(workspace)
    write_projection_frontier(
        workspace,
        ProjectionFrontier(projection="source-tree", log_hash="deadbeef", log_length=1),
    )

    log_path = workspace / "events.jsonl"
    proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        text=True,
        cwd=workspace,
    )
    assert proc.returncode == 1
    payload = json.loads(proc.stdout.strip())
    assert payload["status"] == "refused"
    assert payload["reason"] == "projection_frontier_mismatch"


def test_source_tree_refuses_when_multiple_projections_declared(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/alpha.meta.yaml", "Alpha")
    write_workspace_configuration(
        workspace,
        WorkspaceConfiguration(
            projections=(
                ProjectionDeclaration(name="source-tree", role=ProjectionRole.COMPLETE, scope="."),
                ProjectionDeclaration(name="scratch", role=ProjectionRole.INCOMPLETE, scope="."),
            )
        ),
    )

    log_path = workspace / "events.jsonl"
    proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        text=True,
        cwd=workspace,
    )
    assert proc.returncode == 1
    payload = json.loads(proc.stdout.strip())
    assert payload["status"] == "refused"
    assert payload["reason"] == "projection_ambiguous"


def test_porcelain_source_tree_refuses_cross_root(tmp_path: Path) -> None:
    workspace = tmp_path
    nodes_dir = workspace / "nodes"
    _write_node(workspace, "nodes/alpha.meta.yaml", "Alpha")

    external = tmp_path.parent / "external_nodes"
    external.mkdir(exist_ok=True)
    (external / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((external / RHIZOME_ROOT_MARKER) / "manifest.json").write_text(
        '{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8"
    )
    write_default_workspace_configuration(external)
    external_nodes = external / "nodes"
    external_nodes.mkdir(parents=True, exist_ok=True)

    log_path = workspace / "events.jsonl"
    proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.porcelain.cli",
            "projection",
            "source-tree",
            "--nodes-dir",
            str(external_nodes),
            "--log",
            str(log_path),
            "--format",
            "json",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        text=True,
    )
    assert proc.returncode == 1
    assert "refused: workspace_boundary" in proc.stderr
