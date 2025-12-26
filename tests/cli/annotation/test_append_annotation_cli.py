from __future__ import annotations

import json
from pathlib import Path

import pytest

from rhizome.ids import random_uuid
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection, dump_node
from rhizome.porcelain.cli import main
from rhizome.workspace import RHIZOME_ROOT_MARKER, default_event_log_path, write_default_workspace_configuration


def _write_target(tmp_path: Path, *, node_type: str = "definition", name: str = "target") -> Node:
    nodes_dir = tmp_path / "nodes"
    nodes_dir.mkdir(parents=True, exist_ok=True)
    node = Node(
        type=node_type,
        id=random_uuid(),
        name=name,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content=f"{name} body"),
        meta=MetaSection(tags=[]),
    )
    dump_node(node, nodes_dir / f"{name}.yaml")
    return node


def test_append_annotation_happy_path(tmp_path: Path, monkeypatch) -> None:
    target = _write_target(tmp_path, name="alpha")
    marker = tmp_path / RHIZOME_ROOT_MARKER
    marker.mkdir(parents=True, exist_ok=True)
    (marker / "manifest.json").write_text(
        '{"format": "rhizome-workspace", "version": 1}\n',
        encoding="utf-8",
    )
    write_default_workspace_configuration(tmp_path)
    monkeypatch.chdir(tmp_path)

    rc = main(
        [
            "append-annotation",
            "alpha",
            "--name",
            "note",
            "--body",
            "alpha note body",
            "--attachment-role",
            "review",
            "--annotation-role",
            "comment",
            "--state",
            "draft",
            "--thread",
            "thread-1",
            "--path",
            "section:1",
            "--order-position",
            "1",
            "--order-key",
            "alpha#1",
            "--projection-source",
            "markdown",
            "--projection-anchor",
            "alpha-1",
            "--projection-path",
            "body:1",
            "--tag",
            "user",
        ]
    )
    assert rc == 0

    log_path = default_event_log_path(tmp_path)
    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    annotation_events = [ev for ev in events if ev.get("type") == "annotation_created"]
    assert len(annotation_events) == 1
    annotation = annotation_events[0]["payload"]["annotation"]
    assert annotation["type"] == "annotation"
    edge = annotation["semantic"]["edges"][0]
    assert edge["kind"] == "annotation"
    assert edge["to"] == target.id
    assert edge["role"] == "review"
    assert edge["path"] == "section:1"

    meta = annotation["meta"]
    assert set(meta["tags"]) >= {"annotation", "user"}
    assert meta["role"] == "comment"
    assert meta["state"] == "draft"
    assert meta["thread"] == "thread-1"
    assert meta["order"] == {"position": 1, "key": "alpha#1"}
    assert meta["projection_hints"]["source"] == "markdown"
    assert meta["projection_hints"]["anchor"] == "alpha-1"
    assert meta["projection_hints"]["path"] == "body:1"

    node_files = list((tmp_path / "nodes").glob("note*.yaml"))
    assert node_files, "annotation node file should be materialized"


def test_append_annotation_rejects_empty_body(tmp_path: Path, monkeypatch) -> None:
    _write_target(tmp_path, name="beta")
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit):
        main(["append-annotation", "beta", "--body", " "])
