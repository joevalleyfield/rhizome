from __future__ import annotations

from pathlib import Path

from rhizome.porcelain.cli import main


def run_cli(tmp_path: Path, argv: list[str]) -> None:
    import os

    prev_cwd = Path.cwd()
    os.chdir(tmp_path)
    try:
        rc = main(argv)
        assert rc == 0
    finally:
        os.chdir(prev_cwd)


def test_flow_build(tmp_path: Path) -> None:
    spec_src = Path(__file__).resolve().parents[1] / "data" / "flows" / "simple_flow_spec.yaml"
    out_dir = tmp_path / "flow_out"
    run_cli(tmp_path, ["flow", "build", "--spec", str(spec_src), "--out", str(out_dir)])

    events_path = out_dir / "events.jsonl"
    assert events_path.exists()
    assert any(events_path.read_text(encoding="utf-8").splitlines())

    node_files = list(out_dir.glob("node_*.yaml"))
    assert node_files, "expected instantiated node files"
