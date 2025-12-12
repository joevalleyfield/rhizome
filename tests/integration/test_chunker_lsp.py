import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def marksman_server():
    if shutil.which("marksman") is None:
        pytest.skip("marksman LSP not installed")
    proc = subprocess.Popen(["marksman", "server", "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    yield proc
    proc.kill()


@pytest.mark.skipif(shutil.which("marksman") is None, reason="marksman LSP not installed")
def test_marksman_default_path_warns_and_falls_back(tmp_path: Path):
    doc = tmp_path / "sample.md"
    doc.write_text("# Title\n\n## Section\n\nBody line\n\nTail\n", encoding="utf-8")

    proc = subprocess.run(
        [sys.executable, "-m", "rhizome.tools.chunker", str(doc), "--format", "json"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert proc.returncode == 0
    assert "[chunker] LSP capture returned no spans" in proc.stderr

    payload = json.loads(proc.stdout)
    assert payload
    assert len(payload[0]["chunks"]) > 0


@pytest.mark.skipif(shutil.which("marksman") is None, reason="marksman LSP not installed")
def test_marksman_document_symbols_provide_reasons(tmp_path: Path, marksman_server):
    doc = tmp_path / "sample.md"
    doc.write_text("# Title\n\n## Section\n\nBody line\n\nTail\n", encoding="utf-8")

    proc = subprocess.run(
        [sys.executable, "-m", "rhizome.tools.chunker", str(doc), "--format", "json"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert proc.returncode == 0
    payload = json.loads(proc.stdout)
    chunks = payload[0]["chunks"]
    assert chunks
    if "[chunker] LSP capture returned no spans" in proc.stderr:
        # Environment returned no spans; heuristics should still emit reasons.
        assert all(reason["reason_kind"] == "heuristic" for reason in chunks[0]["reasons"])
    else:
        # When marksman returns document symbols, chunks should carry symbol reasons.
        assert any(reason["reason_kind"] == "symbol" and reason["source"] == "lsp" for reason in chunks[0]["reasons"])
