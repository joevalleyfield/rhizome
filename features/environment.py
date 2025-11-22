"""Behave environment configuration for Rhizome.

This ensures the ``src/`` tree is on ``sys.path`` so that step definitions
can import the ``rhizome`` package without requiring an installed wheel.
"""

from __future__ import annotations

import sys
from pathlib import Path


def before_all(context) -> None:  # type: ignore[no-untyped-def]
    repo_root = Path(__file__).resolve().parents[1]
    src_path = repo_root / "src"
    if str(src_path) not in sys.path:
        sys.path.insert(0, str(src_path))
    context.cleanup_paths = []
    # Default tmp dir for porcelain steps; can be overridden via userdata.
    context.porcelain_tmp = ".behave-porcelain"


def before_scenario(context, scenario) -> None:  # type: ignore[no-untyped-def]
    if "wip" in scenario.effective_tags:
        scenario.skip("Porcelain CLI story is pending implementation.")


def after_scenario(context, scenario) -> None:  # type: ignore[no-untyped-def]
    # Remove any paths registered for cleanup by steps.
    for path in getattr(context, "cleanup_paths", []):
        if path.exists():
            if path.is_file():
                path.unlink()
            else:
                for child in sorted(path.glob("**/*"), reverse=True):
                    if child.is_file():
                        child.unlink()
                    elif child.is_dir():
                        try:
                            child.rmdir()
                        except OSError:
                            pass
                try:
                    path.rmdir()
                except OSError:
                    pass
    context.cleanup_paths = []
