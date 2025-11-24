from __future__ import annotations

import json
import os
from pathlib import Path

from rhizome.snapshot import load_snapshot
from rhizome.porcelain.cli import main as porcelain_main


def test_bundle_accept_from_markdown_with_snapshot(tmp_path: Path) -> None:
    repo_md = Path("tests/data/markdown/simple.md").resolve()
    md_path = tmp_path / "doc.md"
    md_path.write_text(repo_md.read_text(encoding="utf-8"), encoding="utf-8")

    log_path = (tmp_path / "events.jsonl").resolve()
    snapshot_path = (tmp_path / "snapshot.json").resolve()

    prev_cwd = Path.cwd()
    os.chdir(tmp_path)
    try:
        rc = porcelain_main(
            [
                "bundle",
                "--log",
                str(log_path),
                "accept",
                "--from-md",
                str(md_path),
                "--apply",
                "--snapshot",
                str(snapshot_path),
            ]
        )
        assert rc == 0
    finally:
        os.chdir(prev_cwd)

    assert log_path.exists()
    assert snapshot_path.exists()

    snapshot = load_snapshot(snapshot_path)
    assert snapshot.nodes  # contains document + headings
    assert snapshot.edges  # section edges
    # Sanity: JSON serializable
    json.dumps({"nodes": list(snapshot.nodes.keys()), "edges": list(snapshot.edges.keys())})
