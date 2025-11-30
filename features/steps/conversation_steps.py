from pathlib import Path
import json

from behave import given, then, when

from rhizome.conversation.projection import project_transcript
from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, reduce_events


@given('the conversation transcript "{path}"')
def step_have_transcript(context, path: str) -> None:
    context.transcript_path = Path(path)
    assert context.transcript_path.exists(), f"missing transcript fixture: {context.transcript_path}"


@when("I project the conversation in structural mode")
def step_project_structural(context) -> None:
    context.events = project_transcript(context.transcript_path, mode="structural")


@when("I project the conversation in event mode")
def step_project_events(context) -> None:
    context.events = project_transcript(context.transcript_path, mode="events")


@then("the resulting graph should have 2 nodes and 1 edge in order")
def step_assert_graph(context) -> None:
    graph = BackboneGraph()
    reduce_events(graph, [EventLogEntry.from_dict(evt) for evt in context.events])
    assert len(graph.nodes) == 2
    assert len(graph.edges) == 1
    edge = next(iter(graph.edges.values()))
    assert edge.role == "next"


@then("the append_message events should preserve order and content")
def step_assert_append_messages(context) -> None:
    events = context.events
    assert [e["type"] for e in events] == ["append_message", "append_message"]
    assert [e["payload"]["role"] for e in events] == ["user", "assistant"]
    contents = [e["payload"]["content"] for e in events]
    assert contents[0].startswith("The next clear step")
    assert "The path is tight" in contents[1]
