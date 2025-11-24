from __future__ import annotations

import os
from pathlib import Path

from rhizome.porcelain.cli import main as porcelain_main


def test_markdown_accept_bundle_out_and_export(tmp_path: Path) -> None:
    repo_md = Path("tests/data/markdown/simple.md").resolve()
    md_path = tmp_path / "doc.md"
    md_path.write_text(repo_md.read_text(encoding="utf-8"), encoding="utf-8")

    log_path = (tmp_path / "events.jsonl").resolve()
    snapshot_path = (tmp_path / "snapshot.json").resolve()
    bundle_path = (tmp_path / "bundle.yaml").resolve()
    export_path = (tmp_path / "exported.md").resolve()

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
                "--bundle-out",
                str(bundle_path),
            ]
        )
        assert rc == 0
        rc = porcelain_main(
            [
                "bundle",
                "--log",
                str(log_path),
                "export",
                "--bundle",
                str(bundle_path),
                "--out",
                str(export_path),
            ]
        )
        assert rc == 0
    finally:
        os.chdir(prev_cwd)

    assert bundle_path.exists()
    assert snapshot_path.exists()
    assert export_path.exists()

    content = export_path.read_text(encoding="utf-8")
    assert "Title" in content
    assert "Section A" in content
