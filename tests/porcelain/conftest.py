from pathlib import Path
import shutil

import pytest

from rhizome.workspace import RHIZOME_ROOT_MARKER, write_default_workspace_configuration


@pytest.fixture(autouse=True)
def _porcelain_workspace_root(tmp_path: Path) -> None:
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
