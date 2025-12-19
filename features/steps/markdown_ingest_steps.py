from __future__ import annotations

import json
from pathlib import Path
from behave import given, when, then
from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.workspace import RHIZOME_ROOT_MARKER

@given('I run the bundle accept command with the proposal "{proposal_path}"')
@when('I run the bundle accept command with the proposal "{proposal_path}"')
def step_when_bundle_accept(context, proposal_path):
    context.proposal_path = Path(proposal_path).resolve()
    assert context.proposal_path.exists(), f"Proposal file missing: {context.proposal_path}"
    
    # We'll use the porcelain CLI to run the accept command
    import subprocess
    
    # Use a temporary event log for this test
    context.output_dir = context.proposal_path.parent
    (context.output_dir / RHIZOME_ROOT_MARKER).touch()
    context.events_path = context.output_dir / "events.jsonl"
    context.nodes_dir = context.output_dir / "nodes"
    
    subprocess.run(
        [
            "python",
            "-m",
            "rhizome.porcelain.cli",
            "bundle",
            "accept",
            "--log",
            str(context.events_path),
            "--nodes-dir",
            str(context.nodes_dir),
            "--proposal",
            str(context.proposal_path),
            "--apply",
        ],
        check=True,
    )
    
    if hasattr(context, "cleanup_paths"):
        context.cleanup_paths.append(context.events_path)
        context.cleanup_paths.append(context.nodes_dir)

@then('the event log should contain "node_created" events for the proposed nodes')
def step_then_event_log_contains_nodes(context):
    assert context.events_path.exists(), "Event log missing"
    events = list(replay_events(context.events_path))
    
    # Load proposal to know what to expect
    proposal_data = json.loads(context.proposal_path.read_text(encoding="utf-8"))
    bundle_nodes = proposal_data["bundle"]["nodes"]
    
    created_node_ids = set()
    for event in events:
        if event.type == "node_created":
            node_payload = event.payload.get("node", {})
            created_node_ids.add(node_payload.get("id"))
            
    # Check that all proposed nodes were created
    # Note: The proposal contains node IDs. The apply command should respect them or map them.
    # For now, we assume it respects them or we check by name/count.
    # Let's check count and intersection.
    assert len(created_node_ids) >= len(bundle_nodes)
    for node_id in bundle_nodes:
        assert node_id in created_node_ids, f"Node {node_id} not found in created events"

@then('the graph should contain the nodes from the proposal')
def step_then_graph_contains_nodes(context):
    graph = reduce_events(BackboneGraph(), replay_events(context.events_path))
    
    proposal_data = json.loads(context.proposal_path.read_text(encoding="utf-8"))
    bundle_nodes = proposal_data["bundle"]["nodes"]
    
    for node_id in bundle_nodes:
        assert node_id in graph.nodes, f"Node {node_id} missing from graph"


@when('I run the bundle export command for "{bundle_id}" into "{out_path}"')
def step_when_bundle_export(context, bundle_id, out_path):
    context.export_path = Path(out_path).resolve()
    context.export_path.parent.mkdir(parents=True, exist_ok=True)
    (context.export_path.parent / RHIZOME_ROOT_MARKER).touch()
    
    # Extract bundle definition from proposal and save as YAML
    proposal_data = json.loads(context.proposal_path.read_text(encoding="utf-8"))
    bundle_data = proposal_data["bundle"]
    
    import yaml
    bundle_yaml_path = context.output_dir / "bundle.yaml"
    bundle_yaml_path.write_text(yaml.safe_dump(bundle_data), encoding="utf-8")
    
    import subprocess
    subprocess.run(
        [
            "python",
            "-m",
            "rhizome.porcelain.cli",
            "bundle",
            "export",
            "--log",
            str(context.events_path),
            "--nodes-dir",
            str(context.nodes_dir),
            "--bundle",
            str(bundle_yaml_path),
            "--out",
            str(context.export_path),
        ],
        check=True,
    )
    
    if hasattr(context, "cleanup_paths"):
        context.cleanup_paths.append(context.export_path)
        context.cleanup_paths.append(bundle_yaml_path)


@then('the exported markdown file should contain "{text}"')
def step_then_exported_contains(context, text):
    assert context.export_path.exists(), "Exported file missing"
    content = context.export_path.read_text(encoding="utf-8")
    assert text in content, f"Text '{text}' not found in exported markdown"
