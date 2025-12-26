from __future__ import annotations

from pathlib import Path

from rhizome.workspace import RHIZOME_ROOT_MARKER, write_default_workspace_configuration


def ensure_workspace_root(root: Path) -> None:
    marker = root / RHIZOME_ROOT_MARKER
    if marker.exists() and not marker.is_dir():
        marker.unlink()
    marker.mkdir(parents=True, exist_ok=True)
    manifest = marker / "manifest.json"
    if not manifest.exists():
        manifest.write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(root)
