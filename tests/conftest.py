"""Pytest configuration helpers.

These hooks also keep the working tree clean so CLI tests never see leftover
`events.jsonl` / `snapshot.json` files from a previous run.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest


def _clean_project_artifacts(root: Path) -> None:
    for entry in ("events.jsonl", "snapshot.json"):
        target = root / entry
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()


@pytest.fixture(scope="session", autouse=True)
def clean_project_root() -> None:
    """Remove leftover CLI outputs from the project root before tests start."""
    root = Path(__file__).resolve().parent.parent
    _clean_project_artifacts(root)
    yield
    _clean_project_artifacts(root)


# Ensure repository root is on sys.path so ``import tests`` works when pytest
# is invoked from nested directories.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
