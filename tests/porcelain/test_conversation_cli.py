from __future__ import annotations

import io
import shutil
import sys
from pathlib import Path

import pytest

from rhizome.porcelain.cli import main
from rhizome.workspace import RHIZOME_ROOT_MARKER


def test_conversation_last_pairs_prompt_and_response(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(tmp_path)

    monkeypatch.setattr(sys, "stdin", io.StringIO("first prompt\n"))
    assert main(["ingest", "prompt"]) == 0

    monkeypatch.setattr(sys, "stdin", io.StringIO("first response\n"))
    assert main(["ingest", "response"]) == 0

    monkeypatch.setattr(sys, "stdin", io.StringIO("latest prompt\nline two\n"))
    assert main(["ingest", "prompt"]) == 0

    monkeypatch.setattr(sys, "stdin", io.StringIO("latest response\n"))
    assert main(["ingest", "response"]) == 0

    assert main(["conversation", "last"]) == 0
    output = capsys.readouterr().out

    assert "Prompt:" in output
    assert "latest prompt\nline two\n" in output
    assert "Response:" in output
    assert "latest response\n" in output


def test_conversation_refuses_without_root(tmp_path: Path, monkeypatch) -> None:
    shutil.rmtree(tmp_path / RHIZOME_ROOT_MARKER, ignore_errors=True)
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit, match="refused"):
        main(["conversation", "last"])
