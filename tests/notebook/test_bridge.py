"""Unit tests for the Notebook Bridge adapter."""

import pytest
from rhizome.notebook.bridge import NotebookCell, NotebookSession, session_to_events


def test_session_to_events_empty():
    """Test that an empty session produces no events."""
    session = NotebookSession(id="test-session", cells=[])
    events = session_to_events(session)
    assert events == []


def test_session_to_events_single_cell():
    """Test that a single cell produces a node_created event."""
    cell = NotebookCell(id="cell-1", cell_type="code", source="print('hello')")
    session = NotebookSession(id="test-session", cells=[cell])
    
    events = session_to_events(session)
    assert len(events) == 1
    
    event = events[0]
    assert event["type"] == "node_created"
    assert event["context"] == "test-session"
    
    node = event["payload"]["node"]
    assert node["id"] == "cell-1"
    assert node["type"] == "annotation"
    assert node["body"]["content"] == "print('hello')"
    assert "notebook_cell" in node["meta"]["tags"]
    assert node["meta"]["order"] == {"position": 0}


def test_session_to_events_multiple_cells_linked():
    """Test that multiple cells are linked sequentially."""
    cell1 = NotebookCell(id="c1", cell_type="markdown", source="# Header")
    cell2 = NotebookCell(id="c2", cell_type="code", source="x = 1")
    cell3 = NotebookCell(id="c3", cell_type="code", source="print(x)")
    
    session = NotebookSession(id="sess-1", cells=[cell1, cell2, cell3])
    events = session_to_events(session)
    
    # Expect:
    # 1. node_created (c1)
    # 2. node_created (c2)
    # 3. edge_created (c1 -> c2)
    # 4. node_created (c3)
    # 5. edge_created (c2 -> c3)
    assert len(events) == 5
    
    # Verify types
    types = [e["type"] for e in events]
    assert types == [
        "node_created",
        "node_created",
        "edge_created",
        "node_created",
        "edge_created"
    ]
    
    # Verify edges
    edge1 = events[2]["payload"]["edge"]
    assert edge1["from"] == "c1"
    assert edge1["to"] == "c2"
    assert edge1["role"] == "next"
    
    edge2 = events[4]["payload"]["edge"]
    assert edge2["from"] == "c2"
    assert edge2["to"] == "c3"
    assert edge2["role"] == "next"

    # Order tags should reflect position
    orders = [ev["payload"]["node"]["meta"]["order"] for ev in events if ev["type"] == "node_created"]
    assert orders == [{"position": 0}, {"position": 1}, {"position": 2}]


def test_session_to_events_id_stability():
    """Test that processing the same session twice produces identical event IDs."""
    cell1 = NotebookCell(id="c1", cell_type="code", source="x=1")
    cell2 = NotebookCell(id="c2", cell_type="code", source="y=2")
    session = NotebookSession(id="stable-session", cells=[cell1, cell2])

    events1 = session_to_events(session)
    events2 = session_to_events(session)

    assert len(events1) == len(events2)
    for e1, e2 in zip(events1, events2):
        assert e1["id"] == e2["id"]
        # Also check that edge IDs are stable
        if e1["type"] == "edge_created":
            assert e1["payload"]["edge"]["id"] == e2["payload"]["edge"]["id"]
