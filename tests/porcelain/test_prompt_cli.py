from __future__ import annotations

import io
import sys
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


def _seed_conversation(tmp_path: Path, monkeypatch, *, prompt: str, response: str) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "stdin", io.StringIO(prompt))
    assert main(["ingest", "prompt"]) == 0
    monkeypatch.setattr(sys, "stdin", io.StringIO(response))
    assert main(["ingest", "response"]) == 0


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


def test_prompt_framed_section_only(tmp_path: Path, monkeypatch, capsys) -> None:
    response_text = (
        "# Setup\n"
        "Use the steps.\n\n"
        "```bash\n"
        "$ echo hi\n"
        "```\n"
        "\n"
        "```bash\n"
        "$ echo bye\n"
        "```\n"
    )
    _seed_conversation(tmp_path, monkeypatch, prompt="How do I echo?\n", response=response_text)

    assert main(["select", "section:Setup"]) == 0
    assert main(["prompt", "--framed", "What next?"]) == 0
    output = capsys.readouterr().out

    assert "Original question:" in output
    assert "How do I echo?" in output
    assert "Relevant response section:" in output
    assert "Setup" in output
    assert "Use the steps." in output
    assert "Code:" in output
    assert "$ echo hi" in output
    assert "$ echo bye" in output


def test_prompt_framed_section_and_item(tmp_path: Path, monkeypatch, capsys) -> None:
    response_text = (
        "# Setup\n"
        "Use the steps.\n\n"
        "```bash\n"
        "$ echo hi\n"
        "```\n"
        "\n"
        "```bash\n"
        "$ echo bye\n"
        "```\n"
    )
    _seed_conversation(tmp_path, monkeypatch, prompt="How do I echo?\n", response=response_text)

    assert main(["select", "outline:2"]) == 0
    assert main(["prompt", "--framed", "What next?"]) == 0
    output = capsys.readouterr().out

    assert "Relevant response section:" in output
    assert "Setup" in output
    assert "Code:" in output
    assert "```bash" in output
    assert "$ echo hi" in output
    assert "$ echo bye" not in output


def test_prompt_framed_refuses_empty_selection(tmp_path: Path, monkeypatch) -> None:
    selection = Selection(selector="outline:1", response_id="resp-1", entries=[])
    save_selection(tmp_path, selection)
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit, match="selection is empty"):
        main(["prompt", "--framed", "Anything"])
