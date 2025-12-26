from pathlib import Path
import shutil

from rhizome.porcelain import api
from rhizome.workspace import RHIZOME_ROOT_MARKER, write_default_workspace_configuration
from rhizome.tools.chunker import Chunk


def test_emit_edit_preview(tmp_path: Path):
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
    result = api.emit_edit(
        log_path=tmp_path / "events.jsonl",
        doc_identity="sample.md",
        projection_origin="markdown",
        chunk_id="c1",
        start=0,
        end=5,
        text="hello",
        semantic_role={"kind": "section", "scope": "markdown"},
        actor="user@example.com",
        tool="tui",
        version="0.1.0",
        preview=True,
    )
    assert result["status"] == "ok"
    assert result["preview"] is True


def test_emit_relabel_preview(tmp_path: Path):
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
    chunk = Chunk(
        chunk_id="c1",
        start=0,
        end=5,
        text="hello",
        semantic_role={"kind": "section", "scope": "markdown"},
        reasons=[],
    )
    result = api.emit_relabel(
        log_path=tmp_path / "events.jsonl",
        doc_identity="sample.md",
        projection_origin="markdown",
        chunk=chunk,
        new_role={"kind": "callout", "scope": "markdown"},
        actor="user@example.com",
        tool="tui",
        version="0.1.0",
        preview=True,
    )
    assert result["status"] == "ok"
