"""Shared projection metadata validator coverage."""

from pathlib import Path
import shutil

from rhizome.flows.simple_flow import build_flow
from rhizome.markdown import parse_markdown_bundle
from rhizome.notebook.bridge import NotebookCell, NotebookSession, session_to_events
from rhizome.projection.metadata import validate_projection_hints, validate_projection_metadata
from rhizome.workspace import RHIZOME_ROOT_MARKER, write_default_workspace_configuration


def test_projection_hints_rejects_unknown_fields() -> None:
    result = validate_projection_hints({"source": "markdown", "anchor": "a1", "unknown": "x"})
    assert not result.ok
    assert any(err.path == "projection_hints.unknown" for err in result.errors)


def test_projection_metadata_accepts_aliases_and_order() -> None:
    result = validate_projection_metadata(
        {"source": "markdown", "path": "doc.md", "anchor": "h1", "order": {"position": 1}}, canonical_origin_key="origin"
    )
    assert result.ok, result.errors
    assert result.value["origin"] == "markdown"
    assert result.value["order"] == {"position": 1}


def test_markdown_projection_metadata_validates() -> None:
    proposal = parse_markdown_bundle(Path("tests/data/markdown/simple.md"))
    for node in proposal.nodes:
        validation = validate_projection_hints(node["meta"]["projection_hints"])
        assert validation.ok, validation.errors
    for edge in proposal.edges:
        validation = validate_projection_metadata(edge.get("projection", {}))
        assert validation.ok, validation.errors


def test_notebook_projection_metadata_validates() -> None:
    session = NotebookSession(
        id="nb-meta",
        cells=[
            NotebookCell(id="c1", cell_type="markdown", source="# Title"),
            NotebookCell(id="c2", cell_type="code", source="print('x')"),
        ],
    )
    events = session_to_events(session)

    for event in events:
        projection = event.get("metadata", {}).get("projection")
        if projection:
            validation = validate_projection_metadata(projection, canonical_origin_key="origin")
            assert validation.ok, validation.errors
        node = event.get("payload", {}).get("node")
        if node:
            hints = node.get("meta", {}).get("projection_hints", {})
            hint_validation = validate_projection_hints(hints)
            assert hint_validation.ok, hint_validation.errors


def test_flow_projection_metadata_validates(tmp_path: Path) -> None:
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
    spec_path = Path("tests/data/flows/simple_flow_spec.yaml")
    output_dir = tmp_path / "flow"
    events = build_flow(spec_path, output_dir)

    for event in events:
        projection = event.get("metadata", {}).get("projection")
        if projection:
            validation = validate_projection_metadata(projection, canonical_origin_key="origin")
            assert validation.ok, validation.errors
        node = event.get("payload", {}).get("node")
        if node and "meta" in node and "projection_hints" in node["meta"]:
            hints_validation = validate_projection_hints(node["meta"]["projection_hints"])
            assert hints_validation.ok, hints_validation.errors
