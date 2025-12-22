from pathlib import Path
import os
import shutil
import tempfile

import pytest

from rhizome.workspace import (
    LEGACY_ROOT_MARKER,
    RHIZOME_ROOT_MARKER,
    WorkspaceResolutionReason,
    resolve_workspace_context,
)


def _touch_marker(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    (path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")


def _clear_temp_markers(path: Path) -> None:
    base = Path(tempfile.gettempdir()).resolve()
    for parent in [path, *path.parents]:
        try:
            resolved = parent.resolve()
        except FileNotFoundError:
            resolved = parent
        if resolved == base or base in resolved.parents:
            for marker_name in (RHIZOME_ROOT_MARKER, LEGACY_ROOT_MARKER):
                marker = resolved / marker_name
                if not marker.exists():
                    continue
                if marker.is_file():
                    try:
                        os.chmod(marker, 0o600)
                        marker.unlink()
                    except OSError:
                        pass
                    continue
                def _onerror(func, target, _exc):
                    try:
                        os.chmod(target, 0o700)
                        func(target)
                    except OSError:
                        pass

                shutil.rmtree(marker, onerror=_onerror)
        if resolved == base:
            break


@pytest.mark.parametrize(
    "setup, target_rel, expected_root_rel, expected_reason",
    [
        ("no_root", "scratch/notes.md", None, WorkspaceResolutionReason.NO_RHIZOME_ROOT),
        ("workspace_like", "workspace_like/docs/notes.md", None, WorkspaceResolutionReason.NO_RHIZOME_ROOT),
        ("single_root", "project/docs/notes.md", "project", WorkspaceResolutionReason.RHIZOME_OWNED),
        ("nested_root_parent", "workspace/docs/notes.md", "workspace", WorkspaceResolutionReason.RHIZOME_OWNED),
        ("nested_root_child", "workspace/subspace/data/input.csv", "workspace/subspace", WorkspaceResolutionReason.RHIZOME_OWNED),
        ("external", "external/dataset.csv", None, WorkspaceResolutionReason.NO_RHIZOME_ROOT),
    ],
)

def test_workspace_resolution_examples(tmp_path, setup, target_rel, expected_root_rel, expected_reason):
    if expected_root_rel is None:
        _clear_temp_markers(tmp_path)
    if setup == "single_root":
        _touch_marker(tmp_path / "project")
    elif setup == "nested_root_parent":
        _touch_marker(tmp_path / "workspace")
        _touch_marker(tmp_path / "workspace" / "subspace")
    elif setup == "nested_root_child":
        _touch_marker(tmp_path / "workspace")
        _touch_marker(tmp_path / "workspace" / "subspace")
    elif setup == "external":
        _touch_marker(tmp_path / "workspace")
    target = tmp_path / target_rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.touch()

    context = resolve_workspace_context(target)

    if expected_root_rel is None:
        assert context.root_path is None
    else:
        assert context.root_path == tmp_path / expected_root_rel
    assert context.reason == expected_reason
    assert context.in_jurisdiction == (context.reason == WorkspaceResolutionReason.RHIZOME_OWNED)
