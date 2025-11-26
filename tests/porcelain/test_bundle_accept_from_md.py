from __future__ import annotations

import json
import os
from pathlib import Path

from rhizome.event_log import replay_events
from rhizome.porcelain.cli import main as porcelain_main


def test_bundle_accept_from_markdown_dry_run_and_apply(tmp_path: Path) -> None:
    repo_md = Path("tests/data/markdown/simple.md").resolve()
    md_path = tmp_path / "doc.md"
    md_path.write_text(repo_md.read_text(encoding="utf-8"), encoding="utf-8")

    log_path = (tmp_path / "events.jsonl").resolve()
    prev_cwd = Path.cwd()
    os.chdir(tmp_path)
    try:
        # Keep paths absolute so assertions work after restoring CWD.

        # Dry-run should print events and not write log.
        rc = porcelain_main(
            [
                "bundle",
                "accept",
                "--log",
                str(log_path),
                "--from-md",
                str(md_path),
            ]
        )
        assert rc == 0
        assert not log_path.exists()

        # Apply should append events to the log.
        rc = porcelain_main(
            [
                "bundle",
                "accept",
                "--log",
                str(log_path),
                "--from-md",
                str(md_path),
                "--apply",
            ]
        )
        assert rc == 0
        assert log_path.exists()
    finally:
        os.chdir(prev_cwd)

    events = list(replay_events(log_path))
    types = [e.type for e in events]
    assert "node_created" in types and "edge_created" in types

    # Events should be JSON-serializable and include payloads.
    for event in events:
        payload_json = json.dumps(event.payload, ensure_ascii=False)
        assert payload_json  # simple sanity check
