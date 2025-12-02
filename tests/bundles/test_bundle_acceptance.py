from pathlib import Path

from rhizome.bundle_acceptance import plan_bundle_acceptance
from rhizome.bundles import Bundle
from rhizome.event_log import EventLogEntry, replay_events
from rhizome.graph import BackboneGraph, apply_event, reduce_events
from rhizome.markdown import BundleProposal, parse_markdown_bundle
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection
from tests.flow_constants import FLOW_NODE_IDS


def _canonical_graph() -> BackboneGraph:
    return reduce_events(BackboneGraph(), replay_events(Path("tests/data/events/simple_flow.jsonl")))


def test_valid_acceptance_emits_events_and_updates_graph() -> None:
    canonical = _canonical_graph()
    bundle = Bundle(
        id="bundle-accept-demo",
        name="Acceptance Demo",
        nodes=["note-1"],
        edges=["note-edge"],
        events=[],
        metadata={},
    )
    proposal = BundleProposal(
        bundle=bundle,
        nodes=[
            {
                "type": "annotation",
                "id": "note-1",
                "name": "Note 1",
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": "note content"},
                "meta": {"tags": ["heading"]},
            }
        ],
        edges=[
            {
                "id": "note-edge",
                "type": "annotation",
                "from": FLOW_NODE_IDS["story"],
                "to": "note-1",
                "role": "section",
            }
        ],
        outline="",
        toc="",
        slug_map={},
    )

    result = plan_bundle_acceptance(
        proposal,
        canonical,
        actor="tester",
        context="demo",
        timestamp="2025-01-02T00:00:00Z",
    )
    assert result.valid
    assert result.messages == []
    assert [e["type"] for e in result.events] == ["node_created", "edge_created"]

    for event_dict in result.events:
        entry = EventLogEntry.from_dict(event_dict)
        apply_event(canonical, entry)

    assert "note-1" in canonical.nodes
    assert any(edge.to_id == "note-1" for edge in canonical.edges.values())


def test_semantic_cycle_is_rejected() -> None:
    canonical = _canonical_graph()
    bundle = Bundle(
        id="bundle-cycle",
        name="Cycle Bundle",
        nodes=[],
        edges=["cycle-edge"],
        events=[],
        metadata={},
    )
    proposal = BundleProposal(
        bundle=bundle,
        nodes=[],
        edges=[
            {
                "id": "cycle-edge",
                "type": "semantic",
                "from": FLOW_NODE_IDS["story"],
                "to": FLOW_NODE_IDS["sequence"],
            }
        ],
        outline="",
        toc="",
        slug_map={},
    )

    result = plan_bundle_acceptance(proposal, canonical, timestamp="2025-01-02T00:00:00Z")
    assert not result.valid
    assert result.events == []
    assert any("cycle" in msg.text for msg in result.messages)


def test_markdown_proposal_round_trip_into_graph() -> None:
    canonical = BackboneGraph()  # start empty
    proposal = parse_markdown_bundle(Path("tests/data/markdown/simple.md"))

    result = plan_bundle_acceptance(proposal, canonical, timestamp="2025-01-03T00:00:00Z")
    assert result.valid
    assert not result.messages
    assert [e["type"] for e in result.events].count("node_created") == len(proposal.bundle.nodes)
    assert [e["type"] for e in result.events].count("edge_created") == len(proposal.bundle.edges)

    for event_dict in result.events:
        entry = EventLogEntry.from_dict(event_dict)
        apply_event(canonical, entry)
        if entry.type == "node_created":
            hints = entry.payload["node"]["meta"].get("projection_hints", {})  # type: ignore[index]
            assert hints.get("uuid"), "projection uuid hint should be present"

    assert set(canonical.nodes.keys()) == set(proposal.bundle.nodes)
    assert set(edge.id for edge in canonical.edges.values()) == set(proposal.bundle.edges)


def test_bundle_with_missing_declared_node_is_rejected() -> None:
    canonical = BackboneGraph()
    bundle = Bundle(
        id="bundle-missing",
        name="Missing Node Bundle",
        nodes=["declared-only"],
        edges=[],
        events=[],
        metadata={},
    )
    proposal = BundleProposal(bundle=bundle, nodes=[], edges=[], outline="", toc="", slug_map={})
    result = plan_bundle_acceptance(proposal, canonical)
    assert not result.valid
    assert result.events == []
    assert any("declared-only" in msg.text for msg in result.messages)


def test_edge_pointing_to_missing_node_is_rejected() -> None:
    canonical = BackboneGraph()
    bundle = Bundle(
        id="bundle-missing-edge",
        name=None,
        nodes=[],
        edges=["e1"],
        events=[],
        metadata={},
    )
    proposal = BundleProposal(
        bundle=bundle,
        nodes=[],
        edges=[
            {
                "id": "e1",
                "type": "semantic",
                "from": "n1",
                "to": "n2",
            }
        ],
        outline="",
        toc="",
        slug_map={},
    )
    result = plan_bundle_acceptance(proposal, canonical)
    assert not result.valid
    assert result.events == []
    assert any("missing from_id" in msg.text or "missing to_id" in msg.text for msg in result.messages)


def test_rejects_unknown_edge_type() -> None:
    canonical = BackboneGraph()
    bundle = Bundle(id="bundle-unknown-edge", name=None, nodes=["n1", "n2"], edges=["e-unk"], events=[], metadata={})
    proposal = BundleProposal(
        bundle=bundle,
        nodes=[
            {
                "type": "definition",
                "id": "n1",
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": "a"},
                "meta": {"tags": []},
            },
            {
                "type": "definition",
                "id": "n2",
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": "b"},
                "meta": {"tags": []},
            },
        ],
        edges=[{"id": "e-unk", "type": "unknown", "from": "n1", "to": "n2"}],
        outline="",
        toc="",
        slug_map={},
    )
    result = plan_bundle_acceptance(proposal, canonical)
    assert not result.valid
    assert any("unsupported type" in msg.text for msg in result.messages)


def test_annotation_edge_allows_non_annotation_source() -> None:
    canonical = BackboneGraph()
    bundle = Bundle(id="bundle-annot-source", name=None, nodes=["def-1", "ann-1"], edges=["edge-ann"], events=[], metadata={})
    proposal = BundleProposal(
        bundle=bundle,
        nodes=[
            {
                "type": "definition",
                "id": "def-1",
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": "d"},
                "meta": {"tags": []},
            },
            {
                "type": "annotation",
                "id": "ann-1",
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": "a"},
                "meta": {"tags": []},
            },
        ],
        edges=[
            {"id": "edge-ann", "type": "annotation", "from": "def-1", "to": "ann-1", "role": "section"},
        ],
        outline="",
        toc="",
        slug_map={},
    )
    result = plan_bundle_acceptance(proposal, canonical)
    assert result.valid


def test_provenance_edge_meta_survives_acceptance() -> None:
    canonical = BackboneGraph()
    bundle = Bundle(
        id="bundle-provenance-meta",
        name=None,
        nodes=["src", "dst"],
        edges=["prov-edge"],
        events=[],
        metadata={},
    )
    proposal = BundleProposal(
        bundle=bundle,
        nodes=[
            {
                "type": "annotation",
                "id": "src",
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": "source"},
                "meta": {"tags": ["source-node"]},
            },
            {
                "type": "annotation",
                "id": "dst",
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": "destination"},
                "meta": {"tags": ["dest-node"]},
            },
        ],
        edges=[
            {
                "id": "prov-edge",
                "type": "annotation",
                "from": "src",
                "to": "dst",
                "role": " derived_from ",
                "projection": {"source": "markdown", "path": "tests/data/md", "anchor": "head"},
                "meta": {"tags": ["provenance:bundle"], "created": "2025-01-02T00:00:00Z"},
            }
        ],
        outline="",
        toc="",
        slug_map={},
    )

    result = plan_bundle_acceptance(proposal, canonical, timestamp="2025-01-02T00:00:00Z")
    assert result.valid

    edge_events = [evt for evt in result.events if evt["type"] == "edge_created"]
    assert len(edge_events) == 1
    payload = edge_events[0]["payload"]["edge"]
    assert payload["role"] == "derived_from"
    assert payload["projection"]["source"] == "markdown"
    assert payload["meta"] == {"tags": ["provenance:bundle"], "created": "2025-01-02T00:00:00Z"}


def test_section_edges_cannot_give_multiple_parents() -> None:
    canonical = BackboneGraph()
    bundle = Bundle(id="bundle-section-cycle", name=None, nodes=["p1", "p2", "child"], edges=["e1", "e2"], events=[], metadata={})
    proposal = BundleProposal(
        bundle=bundle,
        nodes=[
            {"type": "annotation", "id": "p1", "semantic": {"inputs": [], "outputs": [], "edges": []}, "body": {"format": "markdown", "content": "p1"}, "meta": {"tags": []}},
            {"type": "annotation", "id": "p2", "semantic": {"inputs": [], "outputs": [], "edges": []}, "body": {"format": "markdown", "content": "p2"}, "meta": {"tags": []}},
            {"type": "annotation", "id": "child", "semantic": {"inputs": [], "outputs": [], "edges": []}, "body": {"format": "markdown", "content": "child"}, "meta": {"tags": []}},
        ],
        edges=[
            {"id": "e1", "type": "annotation", "from": "p1", "to": "child", "role": "section"},
            {"id": "e2", "type": "annotation", "from": "p2", "to": "child", "role": "section"},
        ],
        outline="",
        toc="",
        slug_map={},
    )
    result = plan_bundle_acceptance(proposal, canonical)
    assert not result.valid
    assert any("multiple parents" in msg.text for msg in result.messages)


def test_projection_uuid_conflict_is_rejected() -> None:
    canonical = BackboneGraph()
    canonical.add_node(
        Node(
            type="definition",
            id="existing",
            name=None,
            semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
            body=BodySection(format="markdown", content="body"),
            meta=MetaSection(tags=[], created=None, modified=None, role=None, state=None, thread=None, projection_hints={"uuid": "uuid-dup"}, order=None, lineage=None),
        )
    )
    bundle = Bundle(id="bundle-uuid-conflict", name=None, nodes=["new"], edges=[], events=[], metadata={})
    proposal = BundleProposal(
        bundle=bundle,
        nodes=[
            {
                "type": "definition",
                "id": "new",
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": "content"},
                "meta": {"tags": [], "projection_hints": {"uuid": "uuid-dup", "source": "markdown"}},
            }
        ],
        edges=[],
        outline="",
        toc="",
        slug_map={},
    )
    result = plan_bundle_acceptance(proposal, canonical)
    assert not result.valid
    assert any("already claimed" in msg.text for msg in result.messages)
