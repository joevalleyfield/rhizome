import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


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
