from __future__ import annotations

import json
import shlex
import subprocess
import sys
from pathlib import Path

from behave import given, then, when
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection, dump_node
from rhizome.projection.identity import anchor_uuid
from rhizome.workspace import default_event_log_path
from features.steps.workspace_helpers import ensure_workspace_root


def _run_cli(context, command: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    parts = shlex.split(command)
    if parts and parts[0] == "rhizome":
        parts = parts[1:]
    full_cmd = [sys.executable, "-m", "rhizome.porcelain.cli"] + parts
    proc = subprocess.run(  # nosec: B603
        full_cmd,
        cwd=workdir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    context.last_returncode = proc.returncode  # type: ignore[attr-defined]
    context.last_stdout = proc.stdout  # type: ignore[attr-defined]
    context.last_stderr = proc.stderr  # type: ignore[attr-defined]
    context.last_command = command  # type: ignore[attr-defined]
    assert proc.returncode == 0, f"Command failed ({command}): {proc.stderr}"


@given("a fresh porcelain workspace")
def step_fresh_workspace(context) -> None:  # type: ignore[no-untyped-def]
    workspace = Path(getattr(context, "porcelain_tmp", ".behave-porcelain"))
    workspace.mkdir(parents=True, exist_ok=True)
    ensure_workspace_root(workspace)
    context.working_dir = workspace  # type: ignore[attr-defined]
    context.cleanup_paths.append(workspace)  # type: ignore[attr-defined]


@given('a markdown note at "{path}" containing "{text}"')
def step_markdown_note(context, path: str, text: str) -> None:  # type: ignore[no-untyped-def]
    base_dir: Path = getattr(context, "working_dir", Path("."))
    note_path = base_dir / path
    note_path.parent.mkdir(parents=True, exist_ok=True)
    note_path.write_text(f"{text}\n", encoding="utf-8")
    context.note_path = note_path  # type: ignore[attr-defined]


@given('a markdown file "{path}" with the following content:')
def step_markdown_file(context, path: str) -> None:  # type: ignore[no-untyped-def]
    base_dir: Path = getattr(context, "working_dir", Path("."))
    note_path = base_dir / path
    note_path.parent.mkdir(parents=True, exist_ok=True)
    note_path.write_text(context.text, encoding="utf-8")
    context.note_path = note_path  # type: ignore[attr-defined]


@when('I run "{command}"')
def step_run_cli_command(context, command: str) -> None:  # type: ignore[no-untyped-def]
    _run_cli(context, command)


@then('the event log should record node and edge creation for "{a}" and "{b}"')
def step_assert_event_log(context, a: str, b: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    log_path = default_event_log_path(workdir)
    assert log_path.exists(), "expected event log to exist"
    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()]

    nodes_by_name = {}
    for event in events:
        if event.get("type") == "node_created":
            node = event["payload"]["node"]
            name = node.get("name")
            if name:
                nodes_by_name[name] = node["id"]

    assert a in nodes_by_name, f"missing node_created for {a}"
    assert b in nodes_by_name, f"missing node_created for {b}"

    uses_edges = [
        ev["payload"]["edge"]
        for ev in events
        if ev.get("type") == "edge_created" and ev["payload"]["edge"].get("role") == "uses"
    ]
    assert uses_edges, "missing edge_created with role uses"
    edge = uses_edges[0]
    assert edge["from"] == nodes_by_name[a]
    assert edge["to"] == nodes_by_name[b]


@then('the snapshot should contain nodes named "{a}" and "{b}" linked by "uses"')
def step_assert_snapshot(context, a: str, b: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    snapshot_path = workdir / "snapshot.json"
    assert snapshot_path.exists(), "expected snapshot.json to exist"
    data = json.loads(snapshot_path.read_text(encoding="utf-8"))

    nodes = data.get("nodes", {})
    name_to_id = {node.get("name"): node_id for node_id, node in nodes.items() if "name" in node}
    assert a in name_to_id, f"snapshot missing node {a}"
    assert b in name_to_id, f"snapshot missing node {b}"

    edges = data.get("edges", {})
    matches = [
        edge
        for edge in edges.values()
        if edge.get("role") == "uses" and edge.get("from") == name_to_id[a] and edge.get("to") == name_to_id[b]
    ]
    assert matches, "snapshot missing uses edge between nodes"


@then('the DOT output should mention "{a}" and "{b}" nodes')
def step_assert_dot_output(context, a: str, b: str) -> None:  # type: ignore[no-untyped-def]
    stdout: str = getattr(context, "last_stdout", "")
    assert a in stdout, f"DOT output missing {a}"
    assert b in stdout, f"DOT output missing {b}"


@when('a bundle file selecting "{a}" and "{b}"')
def step_bundle_file(context, a: str, b: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    bundle_path = workdir / "bundle.yaml"
    content = "\n".join(
        [
            "id: demo-bundle",
            "name: porcelain-demo",
            "nodes:",
            f"  - {a}",
            f"  - {b}",
            "edges: []",
            "events: []",
            "metadata: {}",
        ]
    )
    bundle_path.write_text(content, encoding="utf-8")
    context.bundle_path = bundle_path  # type: ignore[attr-defined]


@then('the file "{path}" should contain {count:d} events')
def step_assert_file_event_count(context, path: str, count: int) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    file_path = workdir / path
    assert file_path.exists(), f"{path} missing"
    lines = [ln for ln in file_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(lines) == count, f"expected {count} events, got {len(lines)}"


@then('the node file "{path}" should exist')
def step_node_file_exists(context, path: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    file_path = workdir / path
    assert file_path.exists(), f"expected {path} to exist"


@then('the node file "{path}" should not exist')
def step_node_file_not_exists(context, path: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    file_path = workdir / path
    assert not file_path.exists(), f"expected {path} to be absent"


@then('the event log should contain a "{etype}" for "{name}"')
def step_event_log_contains_named(context, etype: str, name: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    log_path = default_event_log_path(workdir)
    assert log_path.exists(), "expected event log to exist"
    lines = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    name_to_id = {}
    for event in lines:
        if event.get("type") == "node_created":
            payload = event.get("payload", {})
            node = payload.get("node", {})
            if isinstance(node, dict) and "name" in node and "id" in node:
                name_to_id[node["name"]] = node["id"]
    target_id = name_to_id.get(name, name)

    matches = []
    for event in lines:
        if event.get("type") != etype:
            continue
        payload = event.get("payload", {})
        node = payload.get("node")
        if isinstance(node, dict) and (node.get("name") == name or node.get("id") == target_id):
            matches.append(event)
        if etype == "node_deleted" and payload.get("id") == target_id:
            matches.append(event)
    assert matches, f"expected {etype} for {name} in log"


@then('the event log should contain at least one "{etype}"')
def step_event_log_contains_type(context, etype: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    log_path = default_event_log_path(workdir)
    assert log_path.exists(), "expected event log to exist"
    lines = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert any(ev.get("type") == etype for ev in lines), f"expected at least one {etype} in log"


@when('I run raw command "{command}"')
def step_run_raw_command(context, command: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    parts = shlex.split(command)
    proc = subprocess.run(  # nosec: B603
        parts,
        cwd=workdir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    context.last_returncode = proc.returncode  # type: ignore[attr-defined]
    context.last_stdout = proc.stdout  # type: ignore[attr-defined]
    context.last_stderr = proc.stderr  # type: ignore[attr-defined]
    context.last_command = command  # type: ignore[attr-defined]
    assert proc.returncode == 0, f"Command failed ({command}): {proc.stderr}"


@when("I run raw command")
def step_run_raw_command_block(context) -> None:  # type: ignore[no-untyped-def]
    command = context.text.strip()
    step_run_raw_command(context, command)


@given('a node file "{path}" with body "{body}"')
def step_write_node_file(context, path: str, body: str) -> None:  # type: ignore[no-untyped-def]
    base_dir: Path = getattr(context, "working_dir", Path("."))
    file_path = base_dir / path
    file_path.parent.mkdir(parents=True, exist_ok=True)
    rel_posix = file_path.relative_to(base_dir).as_posix()
    anchor = file_path.stem
    node_id = anchor_uuid("source_tree", rel_posix, anchor)
    node = Node(
        type="annotation",
        id=node_id,
        name=anchor,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content=body),
        meta=MetaSection(
            tags=["projection:source_tree"],
            projection_hints={
                "source": "source_tree",
                "path": rel_posix,
                "anchor": anchor,
                "slug": anchor,
                "uuid": node_id,
            },
        ),
    )
    dump_node(node, file_path)
    context.cleanup_paths.append(file_path.parent)  # type: ignore[attr-defined]


@given('a paired node "{anchor}" with body "{body}"')
def step_write_paired_node(context, anchor: str, body: str) -> None:  # type: ignore[no-untyped-def]
    base_dir: Path = getattr(context, "working_dir", Path("."))
    meta_rel = Path("nodes") / f"{anchor}.meta.yaml"
    content_rel = Path("nodes") / f"{anchor}.content.md"

    meta_path = base_dir / meta_rel
    content_path = base_dir / content_rel
    meta_path.parent.mkdir(parents=True, exist_ok=True)

    rel_posix = meta_rel.as_posix()
    node_id = anchor_uuid("source_tree", rel_posix, anchor)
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
                "path": rel_posix,
                "anchor": anchor,
                "slug": anchor,
                "uuid": node_id,
            },
        ),
    )
    dump_node(node, meta_path)
    content_path.write_text(body, encoding="utf-8")
    context.cleanup_paths.append(meta_path.parent)  # type: ignore[attr-defined]


@when('I overwrite node file "{path}" with body "{body}"')
def step_overwrite_node_file(context, path: str, body: str) -> None:  # type: ignore[no-untyped-def]
    step_write_node_file(context, path, body)


@when('I overwrite file "{path}" with content "{content}"')
def step_overwrite_file_content(context, path: str, content: str) -> None:  # type: ignore[no-untyped-def]
    base_dir: Path = getattr(context, "working_dir", Path("."))
    file_path = base_dir / path
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content, encoding="utf-8")


@when('I delete file "{path}"')
def step_delete_file(context, path: str) -> None:  # type: ignore[no-untyped-def]
    base_dir: Path = getattr(context, "working_dir", Path("."))
    file_path = base_dir / path
    if not file_path.exists():
        raise AssertionError(f"file not found: {path}")
    file_path.unlink()


@then('the event log should contain exactly {count:d} lines')
def step_event_log_line_count(context, count: int) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    log_path = default_event_log_path(workdir)
    assert log_path.exists(), "expected event log to exist"
    lines = [ln for ln in log_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(lines) == count, f"expected {count} lines, got {len(lines)}"


@then('the file "{path}" should exist')
def step_file_exists(context, path: str) -> None:  # type: ignore[no-untyped-def]
    base_dir: Path = getattr(context, "working_dir", Path("."))
    file_path = base_dir / path
    assert file_path.exists(), f"expected {path} to exist"


@then('the event log should include an annotation attached to "{target_name}"')
def step_event_log_annotation_attached(context, target_name: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    log_path = default_event_log_path(workdir)
    assert log_path.exists(), "expected event log to exist"
    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()]

    name_to_id = {}
    for event in events:
        if event.get("type") == "node_created":
            node = event.get("payload", {}).get("node", {})
            if isinstance(node, dict) and "name" in node and "id" in node:
                name_to_id[node["name"]] = node["id"]

    target_id = name_to_id.get(target_name, target_name)
    matches = []
    for event in events:
        if event.get("type") != "annotation_created":
            continue
        annotation = event.get("payload", {}).get("annotation")
        if not isinstance(annotation, dict):
            continue
        semantic = annotation.get("semantic", {})
        edges = semantic.get("edges", []) if isinstance(semantic, dict) else []
        for edge in edges:
            if (
                isinstance(edge, dict)
                and edge.get("kind") == "annotation"
                and edge.get("to") == target_id
            ):
                matches.append(event)
                break

    assert matches, f"expected annotation targeting {target_name}"


@then('the file "{path}" should contain "{text}"')
def step_file_contains_text(context, path: str, text: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    target = workdir / path
    assert target.exists(), f"expected {path} to exist"
    content = target.read_text(encoding="utf-8")
    assert text in content, f"expected '{text}' in {path}"
