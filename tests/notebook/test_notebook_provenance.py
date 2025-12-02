from __future__ import annotations

from rhizome.notebook.bridge import NotebookCell, NotebookSession, session_to_events
from rhizome.projection.identity import anchor_uuid


def test_notebook_session_emits_container_and_reference_edges() -> None:
    session = NotebookSession(
        id="nb-provenance",
        name="Provenance Demo",
        cells=[
            NotebookCell(id="cell-a", cell_type="code", source="print('a')"),
            NotebookCell(id="cell-b", cell_type="code", source="print('b')"),
        ],
    )

    events = session_to_events(session)
    container_id = anchor_uuid("notebook", session.id, "session")

    container_events = [evt for evt in events if evt["type"] == "node_created" and evt["payload"]["node"]["id"] == container_id]
    assert len(container_events) == 1

    reference_edges = [
        evt
        for evt in events
        if evt["type"] == "edge_created" and evt["payload"]["edge"].get("role") == "references"
    ]
    assert len(reference_edges) == len(session.cells)
    for edge in reference_edges:
        mapping = edge["payload"]["edge"]
        assert mapping["to"] == container_id
        assert mapping["projection"]["source"] == "notebook"
