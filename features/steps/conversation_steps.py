import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from behave import given, then, when

from rhizome.conversation.projection import project_transcript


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


def _strip_uuid_fields(value: Any) -> Any:
    """Remove known UUID reference keys before structural comparison."""

    if isinstance(value, dict):
        return {
            key: _strip_uuid_fields(val)
            for key, val in value.items()
            if key not in {"id", "from", "to"}
        }
    if isinstance(value, list):
        return [_strip_uuid_fields(item) for item in value]
    return value


def _projection_order_key(item: dict, index: int) -> tuple[int, int, int]:
    projection = item.get("metadata", {}).get("projection", {})
    order = projection.get("projection_order")
    if isinstance(order, int):
        return (0, order, index)
    return (1, index, 0)


def _sorted_and_stripped(items: list[dict]) -> list[dict]:
    normalized = [
        (_projection_order_key(item, idx), _strip_uuid_fields(item))
        for idx, item in enumerate(items)
    ]
    normalized.sort(key=lambda pair: pair[0])
    return [item for _, item in normalized]


def _normalize_structural_bundle(bundle: dict) -> dict:
    return {
        "metadata": _strip_uuid_fields(bundle.get("metadata", {})),
        "nodes": _sorted_and_stripped(bundle.get("nodes", [])),
        "edges": _sorted_and_stripped(bundle.get("edges", [])),
    }


@then("the CLI and API structural bundles should be equivalent")
def step_compare_structural_bundles(context) -> None:
    cli_bundle = context.bundle
    api_bundle = project_transcript(context.transcript_path, mode="structural")
    normalized_cli = _normalize_structural_bundle(cli_bundle)
    normalized_api = _normalize_structural_bundle(api_bundle)
    assert normalized_cli == normalized_api, "structural bundles diverged between CLI and API"
