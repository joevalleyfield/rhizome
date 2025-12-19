from pathlib import Path

import pytest

from rhizome.workspace import RHIZOME_ROOT_MARKER


@pytest.fixture(autouse=True)
def _porcelain_workspace_root(tmp_path: Path) -> None:
    (tmp_path / RHIZOME_ROOT_MARKER).touch()
