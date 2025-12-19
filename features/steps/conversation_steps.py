import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from behave import given, then, when

from features.steps.projection_helpers import (
    normalize_event_sequence,
    normalize_structural_bundle,
    projection_order_sort_key,
)
from rhizome.conversation.projection import project_transcript
from rhizome.workspace import RHIZOME_ROOT_MARKER

ALLOWED_ROLES = {"user", "assistant", "system"}


@given('the conversation transcript "{path}"')
def step_have_transcript(context, path: str) -> None:
    context.transcript_path = Path(path)
    assert context.transcript_path.exists(), f"missing transcript fixture: {context.transcript_path}"


@when("I project the conversation in structural mode")
def step_project_structural(context) -> None:
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        out_path = Path(tmp.name)
    (out_path.parent / RHIZOME_ROOT_MARKER).touch()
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
    (out_path.parent / RHIZOME_ROOT_MARKER).touch()
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "rhizome.tools.conversation_bundle",
            "--md",
            str(context.transcript_path),
            "--out",
            str(out_path),
            "--mode",
            "events",
            "--actor",
            "conversation_projection",
        ],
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
    nodes = bundle["nodes"]
    edges = bundle["edges"]
    assert len(nodes) == 2
    assert len(edges) == 1
    _assert_structural_bundle_invariants(bundle, context.transcript_path.as_posix())


@then("the append_message events should preserve order and content")
def step_assert_append_messages(context) -> None:
    events = context.events
    assert [e["type"] for e in events] == ["append_message", "append_message"]
    assert [e["payload"]["role"] for e in events] == ["user", "assistant"]
    contents = [e["payload"]["content"] for e in events]
    assert contents[0].startswith("The next clear step")
    assert "The path is tight" in contents[1]
    _assert_event_sequence_invariants(events, context.transcript_path.as_posix())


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


def _assert_projection_metadata_block(
    projection: dict,
    path: str,
    *,
    order: int | None = None,
    require_id: bool = False,
    require_source: bool = False,
) -> None:
    assert projection.get("projection_type") == "conversation"
    if order is not None:
        assert projection.get("projection_order") == order
    if require_id:
        assert isinstance(projection.get("projection_id"), str)
    if require_source:
        assert projection.get("projection_source") == path
    if projection.get("path") is not None:
        assert projection["path"] == path
    if projection.get("source") is not None:
        assert projection["source"] == "conversation"


def _assert_structural_bundle_invariants(bundle: dict, path: str) -> None:
    assert set(bundle.keys()) == {"nodes", "edges", "metadata"}
    metadata = bundle["metadata"]
    assert metadata.get("projection_type") == "conversation"
    nodes = bundle["nodes"]
    edges = bundle["edges"]
    assert isinstance(nodes, list)
    assert isinstance(edges, list)
    ordered_nodes = sorted(
        nodes, key=lambda node: node["metadata"]["projection"]["projection_order"]
    )
    assert ordered_nodes, "expected at least one structural node"
    node_order_by_id = {
        node["id"]: node["metadata"]["projection"]["projection_order"] for node in ordered_nodes
    }
    for idx, node in enumerate(ordered_nodes):
        assert node["type"] == "annotation"
        assert node["annotation_type"] == "conversation_message"
        node_metadata = node["metadata"]
        assert node_metadata.get("role") in ALLOWED_ROLES
        projection = node_metadata["projection"]
        _assert_projection_metadata_block(projection, path, order=idx, require_id=True)
    expected_edge_count = max(len(ordered_nodes) - 1, 0)
    assert len(edges) == expected_edge_count
    if not edges:
        return
    sorted_edges = sorted(
        edges,
        key=lambda edge: node_order_by_id.get(edge["from"], -1),  # type: ignore[index]
    )
    for idx, edge in enumerate(sorted_edges):
        assert edge["semantic_type"] == "next"
        assert edge["from"] == ordered_nodes[idx]["id"]
        assert edge["to"] == ordered_nodes[idx + 1]["id"]
        projection = edge["metadata"]["projection"]
        _assert_projection_metadata_block(projection, path, require_source=True)


def _assert_event_sequence_invariants(events: list[dict], path: str) -> None:
    ordered_events = sorted(
        events,
        key=lambda event: event["metadata"]["projection"]["projection_order"],
    )
    assert ordered_events, "expected at least one append_message event"
    for idx, event in enumerate(ordered_events):
        assert event["type"] == "append_message"
        assert event.get("actor") == "conversation_projection"
        assert event.get("context") == path
        payload = event["payload"]
        assert payload["role"] in ALLOWED_ROLES
        assert isinstance(payload["content"], str)
        projection = event["metadata"]["projection"]
        _assert_projection_metadata_block(
            projection, path, order=idx, require_id=True, require_source=True
        )


def _strip_provenance_fields(event: dict) -> dict:
    copy = json.loads(json.dumps(event))
    meta = copy.get("metadata")
    if isinstance(meta, dict):
        meta.pop("tool", None)
        meta.pop("version", None)
        if not meta:
            copy.pop("metadata", None)
    return copy


@then("the CLI and API structural bundles should be equivalent")
def step_compare_structural_bundles(context) -> None:
    cli_bundle = context.bundle
    api_bundle = project_transcript(context.transcript_path, mode="structural")
    _assert_structural_bundle_invariants(api_bundle, context.transcript_path.as_posix())
    normalized_cli = normalize_structural_bundle(cli_bundle)
    normalized_api = normalize_structural_bundle(api_bundle)
    assert normalized_cli == normalized_api, "structural bundles diverged between CLI and API"


@then("the CLI and API event bundles should be equivalent")
def step_compare_event_bundles(context) -> None:
    path = context.transcript_path.as_posix()
    cli_events = [_strip_provenance_fields(ev) for ev in context.events]
    api_events = [_strip_provenance_fields(ev) for ev in project_transcript(context.transcript_path, mode="events")]
    _assert_event_sequence_invariants(cli_events, path)
    _assert_event_sequence_invariants(api_events, path)
    normalized_cli = normalize_event_sequence(cli_events, sort_key=projection_order_sort_key)
    normalized_api = normalize_event_sequence(api_events, sort_key=projection_order_sort_key)
    assert normalized_cli == normalized_api, "event bundles diverged between CLI and API"
