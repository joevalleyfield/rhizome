from __future__ import annotations

import io
import shutil
import sys
from pathlib import Path

import pytest

from rhizome.porcelain.cli import main
from rhizome.workspace import RHIZOME_ROOT_MARKER


def test_projection_response_outline_last(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(tmp_path)

    response_text = (
        "# Setup\n"
        "First line.\n\n"
        "Second paragraph.\n\n"
        "```bash\n"
        "$ echo hi\n"
        "```\n\n"
        "## Details\n"
        "- item one\n"
        "- item two\n\n"
        "Paragraph.\n"
    )
    monkeypatch.setattr(sys, "stdin", io.StringIO(response_text))
    assert main(["ingest", "response"]) == 0

    assert main(["projection", "response-outline", "--last"]) == 0
    output = capsys.readouterr().out.strip().splitlines()

    assert output[0] == "# Setup"
    assert output[1] == "- paragraph: First line."
    assert output[2] == "- paragraph: Second paragraph."
    assert output[3] == "- codeblock: bash: $ echo hi"
    assert output[4] == "## Details"
    assert output[5] == "- list:"
    assert output[6] == "  - item: item one"
    assert output[7] == "  - item: item two"
    assert output[8] == "- paragraph: Paragraph."


def test_projection_response_outline_with_paths(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(tmp_path)

    response_text = (
        "# Setup\n"
        "First line.\n\n"
        "Second paragraph.\n\n"
        "```bash\n"
        "$ echo hi\n"
        "```\n\n"
        "## Details\n"
        "- item one\n"
        "- item two\n\n"
        "Paragraph.\n"
    )
    monkeypatch.setattr(sys, "stdin", io.StringIO(response_text))
    assert main(["ingest", "response"]) == 0

    assert main(["projection", "response-outline", "--last", "--with-paths"]) == 0
    output = capsys.readouterr().out.strip().splitlines()

    assert output[0] == "section[1] # Setup"
    assert output[1] == "section[1]/paragraph[1] - paragraph: First line."
    assert output[2] == "section[1]/paragraph[2] - paragraph: Second paragraph."
    assert output[3] == "section[1]/codeblock[1] - codeblock: bash: $ echo hi"
    assert output[4] == "section[1]/section[1] ## Details"
    assert output[5] == "section[1]/section[1]/list[1] - list:"
    assert output[6] == "section[1]/section[1]/list[1]/list_item[1] - item: item one"
    assert output[7] == "section[1]/section[1]/list[1]/list_item[2] - item: item two"
    assert output[8] == "section[1]/section[1]/paragraph[1] - paragraph: Paragraph."


def test_projection_response_outline_refuses_without_root(tmp_path: Path, monkeypatch) -> None:
    shutil.rmtree(tmp_path / RHIZOME_ROOT_MARKER, ignore_errors=True)
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit, match="refused"):
        main(["projection", "response-outline", "--last"])
