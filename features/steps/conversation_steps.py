import json
import subprocess
import sys
import tempfile
from pathlib import Path

from behave import given, then, when


@given('the conversation transcript "{path}"')
def step_have_transcript(context, path: str) -> None:
    context.transcript_path = Path(path)
    assert context.transcript_path.exists(), f"missing transcript fixture: {context.transcript_path}"


@when("I project the conversation in structural mode")
def step_project_structural(context) -> None:
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        out_path = Path(tmp.name)
    result = subprocess.run(
        [sys.executable, "-m", "rhizome.tools.conversation_bundle", "--md", str(context.transcript_path), "--out", str(out_path), "--mode", "structural"],
        capture_output=True,
        text=True,
        check=True,
    )
    context.command_output = result.stdout
    context.bundle_path = out_path
    context.bundle = json.loads(out_path.read_text(encoding="utf-8"))


@when("I project the conversation in event mode")
def step_project_events(context) -> None:
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        out_path = Path(tmp.name)
    result = subprocess.run(
        [sys.executable, "-m", "rhizome.tools.conversation_bundle", "--md", str(context.transcript_path), "--out", str(out_path), "--mode", "events"],
        capture_output=True,
        text=True,
        check=True,
    )
    context.command_output = result.stdout
    context.bundle_path = out_path
    lines = [line for line in out_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    context.events = [json.loads(line) for line in lines]


@then("the resulting graph should have 2 nodes and 1 edge in order")
def step_assert_graph(context) -> None:
    bundle = context.bundle
    assert isinstance(bundle, dict)
    assert bundle["metadata"]["projection_type"] == "conversation"
    nodes = bundle["nodes"]
    edges = bundle["edges"]
    assert len(nodes) == 2
    assert len(edges) == 1
    assert edges[0]["from"] == nodes[0]["id"]
    assert edges[0]["semantic_type"] == "next"


@then("the append_message events should preserve order and content")
def step_assert_append_messages(context) -> None:
    events = context.events
    assert [e["type"] for e in events] == ["append_message", "append_message"]
    assert [e["payload"]["role"] for e in events] == ["user", "assistant"]
    contents = [e["payload"]["content"] for e in events]
    assert contents[0].startswith("The next clear step")
    assert "The path is tight" in contents[1]


@then("the structural bundle can be viewed via the viewer CLI")
def step_view_structural_bundle(context) -> None:
    assert context.bundle_path.exists()
    result = subprocess.run(
        [sys.executable, "-m", "rhizome.tools.viewer", "bundle", "--bundle", str(context.bundle_path)],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Conversation Structural Bundle" in result.stdout
