import json
import os
import shutil
import tempfile
from pathlib import Path

import pytest

from rhizome.workspace import LEGACY_ROOT_MARKER, RHIZOME_ROOT_MARKER, write_default_workspace_configuration

@pytest.fixture
def sample_task_doc_text() -> str:
    return Path("tests/data/sample_task_doc.md").read_text(encoding="utf-8")


@pytest.fixture
def sample_task_doc_symbols() -> dict:
    return json.loads(Path("tests/data/lsp_symbols/sample_task_doc_symbols.json").read_text(encoding="utf-8"))


def _touch_marker(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    marker = path / RHIZOME_ROOT_MARKER
    marker.mkdir(exist_ok=True)
    (marker / "manifest.json").write_text(
        '{"format": "rhizome-workspace", "version": 1}\n',
        encoding="utf-8",
    )
    write_default_workspace_configuration(path)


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


@pytest.fixture
def workspace_marker():
    def _touch(path: Path) -> None:
        _touch_marker(path)

    return _touch


@pytest.fixture
def temp_marker_cleaner():
    def _clean(path: Path) -> None:
        _clear_temp_markers(path)

    return _clean
