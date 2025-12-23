from __future__ import annotations

import io
import shutil
import json
import sys
from pathlib import Path

import pytest

from rhizome.porcelain.cli import main
from rhizome.selection import selection_path
from rhizome.workspace import RHIZOME_ROOT_MARKER


def _seed_response(tmp_path: Path, monkeypatch, text: str) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "stdin", io.StringIO(text))
    assert main(["ingest", "response"]) == 0


def test_select_outline_by_index(tmp_path: Path, monkeypatch, capsys) -> None:
    response_text = (
        "# Setup\n"
        "First line.\n\n"
        "```bash\n"
        "$ echo hi\n"
        "```\n\n"
        "## Details\n"
        "- item one\n\n"
        "Paragraph.\n"
    )
    _seed_response(tmp_path, monkeypatch, response_text)

    assert main(["select", "//codeblock[1]"]) == 0
    payload = json.loads(capsys.readouterr().out)

    assert payload["entries"][0]["kind"] == "codeblock"
    assert payload["entries"][0]["payload"] == "bash: $ echo hi"
    assert selection_path(tmp_path).exists()


def test_select_outline_section_with_descendants(tmp_path: Path, monkeypatch, capsys) -> None:
    response_text = (
        "# Setup\n"
        "Intro.\n\n"
        "## Details\n"
        "- item one\n"
        "- item two\n\n"
        "Paragraph.\n"
    )
    _seed_response(tmp_path, monkeypatch, response_text)

    assert main(["select", "section[1]//paragraph"]) == 0
    payload = json.loads(capsys.readouterr().out)

    assert payload["entries"][0]["kind"] == "paragraph"
    assert len(payload["entries"]) > 1


def test_select_outline_with_surface_prefix(tmp_path: Path, monkeypatch, capsys) -> None:
    response_text = (
        "# Setup\n"
        "Intro.\n\n"
        "```bash\n"
        "$ echo hi\n"
        "```\n"
    )
    _seed_response(tmp_path, monkeypatch, response_text)

    assert main(["select", "outline://codeblock[1]"]) == 0
    payload = json.loads(capsys.readouterr().out)

    assert payload["entries"][0]["kind"] == "codeblock"


def test_select_outline_any_child_index(tmp_path: Path, monkeypatch, capsys) -> None:
    response_text = (
        "Intro line.\n\n"
        "# Setup\n"
        "First line.\n"
    )
    _seed_response(tmp_path, monkeypatch, response_text)

    assert main(["select", "[2]"]) == 0
    payload = json.loads(capsys.readouterr().out)

    assert payload["entries"][0]["kind"] == "section"


def test_select_outline_any_child_within_section(tmp_path: Path, monkeypatch, capsys) -> None:
    response_text = (
        "# Setup\n"
        "First line.\n\n"
        "Second line.\n"
    )
    _seed_response(tmp_path, monkeypatch, response_text)

    assert main(["select", "section[1]/[2]"]) == 0
    payload = json.loads(capsys.readouterr().out)

    assert payload["entries"][0]["kind"] == "paragraph"


def test_select_outline_tree_output(tmp_path: Path, monkeypatch, capsys) -> None:
    response_text = (
        "# Setup\n"
        "Intro.\n\n"
        "## Details\n"
        "- item one\n"
    )
    _seed_response(tmp_path, monkeypatch, response_text)

    assert main(["select", "section[1]", "--tree"]) == 0
    output = capsys.readouterr().out

    assert "selection[1] section [1]" in output
    assert "# Setup" in output
    assert "## Details" in output
    assert "item one" in output


def test_select_outline_show(tmp_path: Path, monkeypatch, capsys) -> None:
    response_text = (
        "# Setup\n"
        "Intro.\n"
    )
    _seed_response(tmp_path, monkeypatch, response_text)
    assert main(["select", "section[1]"]) == 0
    capsys.readouterr()

    assert main(["select", "--show"]) == 0
    output = capsys.readouterr().out

    payload = json.loads(output)
    assert payload["entries"][0]["kind"] == "section"


def test_select_outline_preview_output(tmp_path: Path, monkeypatch, capsys) -> None:
    response_text = (
        "# Setup\n"
        "Intro.\n\n"
        "## Details\n"
        "- item one\n"
    )
    _seed_response(tmp_path, monkeypatch, response_text)

    assert main(["select", "section[1]", "--preview"]) == 0
    output = capsys.readouterr().out

    assert "selection[1] section [1]" in output
    assert "# Setup" in output
    assert "Details" in output


def test_select_refuses_without_root(tmp_path: Path, monkeypatch) -> None:
    shutil.rmtree(tmp_path / RHIZOME_ROOT_MARKER, ignore_errors=True)
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit, match="refused"):
        main(["select", "//paragraph[1]"])
