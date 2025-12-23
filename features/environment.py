"""Behave environment configuration for Rhizome.

This ensures the ``src/`` tree is on ``sys.path`` so that step definitions
can import the ``rhizome`` package without requiring an installed wheel.
"""

from __future__ import annotations

import shutil
import sys
from contextlib import ExitStack
from pathlib import Path


def _remove_path(path: Path) -> None:
    if not path.exists():
        return
    if path.is_file():
        path.unlink()
        return
    shutil.rmtree(path, ignore_errors=True)


def before_all(context) -> None:  # type: ignore[no-untyped-def]
    repo_root = Path(__file__).resolve().parents[1]
    src_path = repo_root / "src"
    if str(src_path) not in sys.path:
        sys.path.insert(0, str(src_path))
    context.cleanup_paths = []
    context.cleanup_stack = ExitStack()
    # Default tmp dir for porcelain steps; can be overridden via userdata.
    context.porcelain_tmp = ".behave-porcelain"
    context.behave_tmp_dirs = [
        Path(".behave-tmp"),
        Path(".behave-tmp-cli"),
        Path(context.porcelain_tmp),
    ]


def before_scenario(context, scenario) -> None:  # type: ignore[no-untyped-def]
    if "wip" in scenario.effective_tags:
        scenario.skip("Porcelain CLI story is pending implementation.")
    context.cleanup_stack = ExitStack()


def after_scenario(context, scenario) -> None:  # type: ignore[no-untyped-def]
    # Remove any paths registered for cleanup by steps.
    for path in getattr(context, "cleanup_paths", []):
        _remove_path(path)
    context.cleanup_paths = []
    for path in getattr(context, "behave_tmp_dirs", []):
        _remove_path(path)
    context.cleanup_stack.close()
