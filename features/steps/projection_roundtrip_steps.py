import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from behave import given, then, when
from features.steps.workspace_helpers import ensure_workspace_root


def _run_snapshot_view(log_path: Path) -> str:
    result = subprocess.run(
        [sys.executable, "-m", "rhizome.tools.snapshot", "view", "--log", str(log_path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


def _prepare_combined_log(context) -> Path:
    log_path = getattr(context, "combined_log", None)
    if log_path is None:
        temp_dir = Path(tempfile.mkdtemp(prefix="rhizome-combined-log-"))
        log_path = temp_dir / "events.jsonl"
        context.combined_log = log_path
    ensure_workspace_root(log_path.parent)
    return log_path


def _prepare_nodes_dir(nodes_dir: str, root: Path | None = None) -> Path:
    source = Path(nodes_dir)
    if root is None:
        temp_dir = Path(tempfile.mkdtemp(prefix="rhizome-nodes-"))
    else:
        temp_dir = root
        temp_dir.mkdir(parents=True, exist_ok=True)
    ensure_workspace_root(temp_dir)
    dest = temp_dir / "nodes"
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(source, dest)
    return dest


def _append_notebook_projection(context, notebook_path: Path, *, prev: Path | None = None) -> None:
    log_path = getattr(context, "combined_log", None)
    assert log_path is not None, "combined log is not initialized"
    cmd = [
        sys.executable,
        "-m",
        "rhizome.tools.notebook_bridge",
        "--in",
        str(notebook_path),
        "--log",
        str(log_path),
    ]
    if prev:
        cmd.extend(["--prev", str(prev)])
    subprocess.run(cmd, capture_output=True, text=True, check=True)
    context.previous_notebook_version = notebook_path


@when("I start a log from that conversation fixture")
@given("I start a log from that conversation fixture")
def step_start_combined_log(context) -> None:
    log_path = _prepare_combined_log(context)
    source = Path("tests/data/conversation/valid_events.jsonl")
    shutil.copy(source, log_path)
    context.previous_notebook_version = None


@when("I append the notebook projection from \"{path}\" to the log")
def step_append_notebook(context, path: str) -> None:
    _append_notebook_projection(context, Path(path))


@when("I append the notebook projection from \"{path}\" to the log using the previous notebook version")
def step_append_notebook_with_prev(context, path: str) -> None:
    prev = getattr(context, "previous_notebook_version", None)
    assert prev is not None, "previous notebook version missing"
    _append_notebook_projection(context, Path(path), prev=prev)


@when("I merge the source-tree projection from \"{nodes_dir}\" into the log")
def step_merge_source_tree_into_log(context, nodes_dir: str) -> None:
    log_path = getattr(context, "combined_log", None)
    assert log_path is not None, "combined log is not initialized"
    nodes_path = _prepare_nodes_dir(nodes_dir, root=log_path.parent)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(nodes_path),
            "--log",
            str(log_path),
            "--apply",
            "--import",
        ],
        capture_output=True,
        text=True,
        check=True,
    )


@when("I view the snapshot of the log")
def step_view_combined_log(context) -> None:
    log_path = getattr(context, "combined_log", None)
    assert log_path is not None, "combined log is not initialized"
    context.snapshot_view_output = _run_snapshot_view(log_path)


@when("I project the conversation to events and view it through snapshot view")
def step_project_events_and_view_snapshot(context) -> None:
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as tmp:
        log_path = Path(tmp.name)
    ensure_workspace_root(log_path.parent)

    subprocess.run(
        [
            sys.executable,
            "-m",
            "rhizome.tools.conversation_bundle",
            "--md",
            str(context.transcript_path),
            "--out",
            str(log_path),
            "--mode",
            "events",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    context.snapshot_view_output = _run_snapshot_view(log_path)


@when("I bridge the notebook \"{path}\" to events and view snapshot view")
def step_bridge_notebook_and_view_snapshot(context, path: str) -> None:
    notebook_path = Path(path)
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as tmp:
        log_path = Path(tmp.name)
    ensure_workspace_root(log_path.parent)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "rhizome.tools.notebook_bridge",
            "--in",
            str(notebook_path),
            "--log",
            str(log_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    context.snapshot_view_output = _run_snapshot_view(log_path)


@when("I apply the source-tree projection from \"{nodes_dir}\" and view snapshot view")
def step_source_tree_projection(context, nodes_dir: str) -> None:
    workspace_dir = Path(tempfile.mkdtemp(prefix="rhizome-source-tree-"))
    ensure_workspace_root(workspace_dir)
    log_path = workspace_dir / "events.jsonl"
    nodes_path = _prepare_nodes_dir(nodes_dir, root=workspace_dir)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(nodes_path),
            "--log",
            str(log_path),
            "--apply",
            "--import",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    context.snapshot_view_output = _run_snapshot_view(log_path)


@when("I combine the conversation fixture with the notebook projection and view the snapshot")
def step_combine_conversation_and_notebook(context) -> None:
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as tmp:
        log_path = Path(tmp.name)
    ensure_workspace_root(log_path.parent)
    shutil.copy(Path("tests/data/conversation/valid_events.jsonl"), log_path)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "rhizome.tools.notebook_bridge",
            "--in",
            "tests/data/notebook/roundtrip.json",
            "--log",
            str(log_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    context.snapshot_view_output = _run_snapshot_view(log_path)


@when("I combine the conversation fixture with the source-tree projection from \"{nodes_dir}\" and view the snapshot")
def step_combine_conversation_and_source_tree(context, nodes_dir: str) -> None:
    workspace_dir = Path(tempfile.mkdtemp(prefix="rhizome-source-tree-"))
    ensure_workspace_root(workspace_dir)
    log_path = workspace_dir / "events.jsonl"
    shutil.copy(Path("tests/data/conversation/valid_events.jsonl"), log_path)
    nodes_path = _prepare_nodes_dir(nodes_dir, root=workspace_dir)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(nodes_path),
            "--log",
            str(log_path),
            "--apply",
            "--import",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    context.snapshot_view_output = _run_snapshot_view(log_path)


@then("the snapshot view summary should report {nodes:d} nodes and {edges:d} edge")
@then("the snapshot view summary should report {nodes:d} nodes and {edges:d} edges")
def step_assert_snapshot_summary(context, nodes: int, edges: int) -> None:
    output = getattr(context, "snapshot_view_output", "")
    assert output, "snapshot view output missing"
    assert f"Nodes ({nodes}):" in output
    assert f"Edges ({edges}):" in output


@then('the snapshot view output should mention "{text}"')
def step_assert_snapshot_mentions(context, text: str) -> None:
    output = getattr(context, "snapshot_view_output", "")
    assert output, "snapshot view output missing"
    assert text in output, f"expected '{text}' in snapshot view output"
