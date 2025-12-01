import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from behave import then, when


def _run_snapshot_view(log_path: Path) -> str:
    result = subprocess.run(
        [sys.executable, "-m", "rhizome.tools.snapshot", "view", "--log", str(log_path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


@when("I project the conversation to events and view it through snapshot view")
def step_project_events_and_view_snapshot(context) -> None:
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as tmp:
        log_path = Path(tmp.name)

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
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as tmp:
        log_path = Path(tmp.name)
    nodes_path = Path(nodes_dir)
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
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as tmp:
        log_path = Path(tmp.name)
    shutil.copy(Path("tests/data/conversation/valid_events.jsonl"), log_path)
    nodes_path = Path(nodes_dir)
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
