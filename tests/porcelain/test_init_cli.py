from __future__ import annotations

from pathlib import Path

from rhizome.porcelain.cli import main
from rhizome.workspace import RHIZOME_ROOT_MARKER, workspace_configuration_path


def test_init_creates_marker_and_artifacts(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)

    assert main(["init"]) == 0

    marker = tmp_path / RHIZOME_ROOT_MARKER
    assert marker.is_dir()
    assert (marker / "README.md").is_file()
    assert (marker / "manifest.json").is_file()
    assert workspace_configuration_path(tmp_path).is_file()
    assert (marker / "events").is_dir()
    assert not (marker / "events" / "events.jsonl").exists()


def test_init_bare_skips_workspace_declaration(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    config_path = workspace_configuration_path(tmp_path)
    if config_path.exists():
        config_path.unlink()

    assert main(["init", "--bare"]) == 0

    marker = tmp_path / RHIZOME_ROOT_MARKER
    assert marker.is_dir()
    assert (marker / "manifest.json").is_file()
    assert not workspace_configuration_path(tmp_path).exists()
