"""Unit tests for the Notebook Bridge adapter."""

from rhizome.notebook.bridge import NotebookCell, NotebookSession, session_to_events
from rhizome.projection.identity import anchor_uuid


def test_session_to_events_empty():
    """An empty session produces the notebook container node only."""
    session = NotebookSession(id="test-session", cells=[])
    events = session_to_events(session)
    container_id = anchor_uuid("notebook", session.id, "session")
    assert len(events) == 1
    container_event = events[0]
    assert container_event["type"] == "node_created"
    assert container_event["payload"]["node"]["id"] == container_id


def test_session_to_events_snapshot_with_edges():
    """A session with cells emits annotation nodes plus sequence edges."""
    cell1 = NotebookCell(id="cell-1", cell_type="markdown", source="# Intro")
    cell2 = NotebookCell(id="cell-2", cell_type="code", source="print('hi')")
    session = NotebookSession(id="nb-1", cells=[cell1, cell2])

    events = session_to_events(session)

    assert [e["type"] for e in events] == [
        "node_created",
        "node_created",
        "edge_created",
        "node_created",
        "edge_created",
        "edge_created",
    ]

    container_id = anchor_uuid("notebook", session.id, "session")
    container_event = events[0]
    assert container_event["payload"]["node"]["id"] == container_id

    node_1_event = next(e for e in events if e["type"] == "node_created" and e["payload"]["node"]["id"] == "cell-1")
    node_1 = node_1_event["payload"]["node"]
    assert node_1["meta"]["tags"][:2] == ["notebook_cell", "cell_type:markdown"]
    assert node_1["meta"]["projection_hints"]["anchor"] == "cell-1"
    assert node_1["meta"]["projection_hints"]["uuid"] == anchor_uuid("notebook", "nb-1", "cell-1")
    assert node_1["meta"]["order"] == {"position": 0}
    assert node_1_event["metadata"]["projection"]["uuid"] == anchor_uuid("notebook", "nb-1", "cell-1")

    edge_event = next(e for e in events if e["type"] == "edge_created" and e["payload"]["edge"]["role"] == "next")
    edge = edge_event["payload"]["edge"]
    assert edge["type"] == "annotation"
    assert edge["from"] == "cell-1"
    assert edge["to"] == "cell-2"
    assert edge["role"] == "next"
    assert edge["meta"]["tags"] == ["notebook_sequence"]
    assert edge_event["metadata"]["projection"]["anchor"] == "cell-2"
    assert edge_event["metadata"]["projection"]["uuid"] == anchor_uuid("notebook", "nb-1", "cell-2")


def test_session_to_events_updates_and_deletes():
    """Differences between sessions produce update/create/delete events."""
    previous = NotebookSession(
        id="nb-2",
        cells=[
            NotebookCell(id="a", cell_type="code", source="x = 1"),
            NotebookCell(id="b", cell_type="markdown", source="text"),
        ],
    )
    current = NotebookSession(
        id="nb-2",
        cells=[
            NotebookCell(id="b", cell_type="markdown", source="updated"),
            NotebookCell(id="c", cell_type="code", source="print('new')"),
        ],
    )

    events = session_to_events(current, previous=previous)

    assert {e["type"] for e in events} == {"node_updated", "node_created", "edge_created", "node_deleted"}
    update_event = next(e for e in events if e["type"] == "node_updated")
    assert update_event["payload"]["prior_id"] == "b"
    created = next(e for e in events if e["type"] == "node_created")
    assert created["payload"]["node"]["id"] == "c"
    deletion = next(e for e in events if e["type"] == "node_deleted")
    assert deletion["payload"]["id"] == "a"


def test_session_to_events_id_stability():
    """Processing the same session twice yields identical event IDs."""
    session = NotebookSession(
        id="stable-session",
        cells=[
            NotebookCell(id="c1", cell_type="code", source="x=1"),
            NotebookCell(id="c2", cell_type="code", source="y=2"),
        ],
    )

    events1 = session_to_events(session)
    events2 = session_to_events(session)

    assert [e["id"] for e in events1] == [e["id"] for e in events2]
    edge_ids_1 = [e["payload"]["edge"]["id"] for e in events1 if e["type"] == "edge_created"]
    edge_ids_2 = [e["payload"]["edge"]["id"] for e in events2 if e["type"] == "edge_created"]
    assert edge_ids_1 == edge_ids_2
