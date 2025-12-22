from __future__ import annotations

import io
import shutil
import sys
from pathlib import Path

import pytest

from rhizome.porcelain.cli import main
from rhizome.workspace import RHIZOME_ROOT_MARKER


def test_log_shows_recent_events(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(tmp_path)

    monkeypatch.setattr(sys, "stdin", io.StringIO("first line\nsecond line\n"))
    assert main(["ingest", "prompt"]) == 0

    monkeypatch.setattr(sys, "stdin", io.StringIO("reply line\n"))
    assert main(["ingest", "response"]) == 0

    assert main(["log"]) == 0
    lines = capsys.readouterr().out.strip().splitlines()

    assert len(lines) == 2
    assert "response_captured" in lines[0]
    assert "reply line" in lines[0]
    assert "prompt_captured" in lines[1]
    assert "first line" in lines[1]


def test_log_refuses_without_root(tmp_path: Path, monkeypatch) -> None:
    shutil.rmtree(tmp_path / RHIZOME_ROOT_MARKER, ignore_errors=True)
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit, match="refused"):
        main(["log"])
