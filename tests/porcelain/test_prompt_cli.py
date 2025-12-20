from __future__ import annotations

from pathlib import Path

import pytest

from rhizome.porcelain.cli import main
from rhizome.selection import Selection, SelectionEntry, save_selection
from rhizome.workspace import RHIZOME_ROOT_MARKER, WorkspaceContext, WorkspaceResolutionReason


def _write_selection(tmp_path: Path) -> None:
    selection = Selection(
        selector="outline:1",
        response_id="resp-1",
        entries=[
            SelectionEntry(
                kind="item",
                section_index=1,
                section_title="Setup",
                item_index=1,
                item_type="code",
                item_content="echo hi",
                item_labels=["example"],
            )
        ],
    )
    save_selection(tmp_path, selection)


def test_prompt_renders_selection_and_question(tmp_path: Path, monkeypatch, capsys) -> None:
    _write_selection(tmp_path)
    monkeypatch.chdir(tmp_path)

    assert main(["prompt", "What next?"]) == 0
    output = capsys.readouterr().out

    assert "Selected content:" in output
    assert "- item 1 (code [example]):" in output
    assert "echo hi" in output
    assert "Question:\nWhat next?" in output


def test_prompt_asks_for_question_when_missing(tmp_path: Path, monkeypatch, capsys) -> None:
    _write_selection(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("builtins.input", lambda _: "What now")

    assert main(["prompt"]) == 0
    output = capsys.readouterr().out

    assert "Question:\nWhat now" in output


def test_prompt_refuses_without_selection(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit, match="selection not found"):
        main(["prompt", "Anything"])


def test_prompt_refuses_without_root(tmp_path: Path, monkeypatch) -> None:
    marker = tmp_path / RHIZOME_ROOT_MARKER
    if marker.exists():
        marker.unlink()
    assert not marker.exists()
    monkeypatch.setattr(
        "rhizome.porcelain.cli.resolve_workspace_context",
        lambda _: WorkspaceContext(
            root_path=None,
            in_jurisdiction=False,
            reason=WorkspaceResolutionReason.NO_RHIZOME_ROOT,
        ),
    )

    with pytest.raises(SystemExit, match="refused"):
        main(["prompt", "Anything"])
