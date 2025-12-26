from pathlib import Path

import pytest

from rhizome.workspace import (
    WorkspaceResolutionReason,
    resolve_workspace_context,
)

@pytest.mark.parametrize(
    "setup, target_rel, expected_root_rel, expected_reason",
    [
        ("no_root", "scratch/notes.md", None, WorkspaceResolutionReason.NO_RHIZOME_ROOT),
        ("workspace_like", "workspace_like/docs/notes.md", None, WorkspaceResolutionReason.NO_RHIZOME_ROOT),
        ("single_root", "project/docs/notes.md", "project", WorkspaceResolutionReason.RHIZOME_OWNED),
        ("root_without_configuration", "project/docs/notes.md", "project", WorkspaceResolutionReason.NO_WORKSPACE_DECLARATION),
        ("nested_root_parent", "workspace/docs/notes.md", "workspace", WorkspaceResolutionReason.RHIZOME_OWNED),
        ("nested_root_child", "workspace/subspace/data/input.csv", "workspace/subspace", WorkspaceResolutionReason.RHIZOME_OWNED),
        ("external", "external/dataset.csv", None, WorkspaceResolutionReason.NO_RHIZOME_ROOT),
    ],
)

def test_workspace_resolution_examples(
    tmp_path,
    setup,
    target_rel,
    expected_root_rel,
    expected_reason,
    workspace_marker,
    temp_marker_cleaner,
):
    if expected_root_rel is None:
        temp_marker_cleaner(tmp_path)
    if setup == "single_root":
        workspace_marker(tmp_path / "project")
    elif setup == "root_without_configuration":
        marker_root = tmp_path / "project"
        marker_root.mkdir(parents=True, exist_ok=True)
        marker = marker_root / ".rhizome"
        marker.mkdir(exist_ok=True)
        (marker / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    elif setup == "nested_root_parent":
        workspace_marker(tmp_path / "workspace")
        workspace_marker(tmp_path / "workspace" / "subspace")
    elif setup == "nested_root_child":
        workspace_marker(tmp_path / "workspace")
        workspace_marker(tmp_path / "workspace" / "subspace")
    elif setup == "external":
        workspace_marker(tmp_path / "workspace")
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
