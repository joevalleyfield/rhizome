"""Pytest configuration helpers."""

from __future__ import annotations

import sys
from pathlib import Path


# Ensure repository root is on sys.path so ``import tests`` works when pytest
# is invoked from nested directories.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
