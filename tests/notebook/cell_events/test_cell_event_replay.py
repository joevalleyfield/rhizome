from pathlib import Path

from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.reducer.notebook_cells import apply_cell_event


def _event(etype: str, payload: dict) -> EventLogEntry:
    return EventLogEntry.from_dict(
        {
            "id": f"id-{etype}",
            "ts": "2025-01-01T00:00:00Z",
            "type": etype,
            "actor": "tester",
            "context": "nb-1",
            "prev": None,
            "hash": "",
            "payload": payload,
        }
    )


def test_cell_events_replay_to_graph() -> None:
    events = [
        _event(
            "cell_created",
            {
                "cell": {
                    "id": "cell:nb-1/c1",
                    "notebook_id": "nb-1",
                    "cell_id": "c1",
                    "cell_type": "code",
                    "language": "python",
                    "source": "x=1",
                    "metadata": {"order": {"position": 0}, "tags": ["notebook:nb-1"]},
                }
            },
        ),
        _event(
            "cell_executed",
            {
                "cell": {
                    "id": "cell:nb-1/c1",
                    "notebook_id": "nb-1",
                    "cell_id": "c1",
                    "cell_type": "code",
                    "language": "python",
                    "source": "x=1",
                    "metadata": {"order": {"position": 0}, "execution_count": 1},
                    "outputs": [{"type": "stream", "text": "hi\n"}],
                }
            },
        ),
    ]

    graph = reduce_events(BackboneGraph(), events)
    node = graph.nodes["cell:nb-1/c1"]
    assert node.meta.order == {"position": 0}
    assert "notebook:nb-1" in node.meta.tags
    assert "execution" in node.body.content
