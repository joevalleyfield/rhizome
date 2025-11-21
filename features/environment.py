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

