from __future__ import annotations

import io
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

    assert output[0] == "## Setup"
    assert output[1] == "- note: First line. Second paragraph."
    assert output[2] == "- code (example): bash: $ echo hi"
    assert output[4] == "## Details"
    assert output[5] == "- list: item one"
    assert output[6] == "- note: Paragraph."


def test_projection_response_outline_refuses_without_root(tmp_path: Path, monkeypatch) -> None:
    (tmp_path / RHIZOME_ROOT_MARKER).unlink()
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit, match="refused"):
        main(["projection", "response-outline", "--last"])
