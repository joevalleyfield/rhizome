"""ID utilities for stable and random UUID generation."""

from __future__ import annotations

import uuid
from typing import Optional


def stable_uuid(namespace: uuid.UUID, name: str) -> str:
    """Generate a deterministic UUID based on a namespace + name."""

    return str(uuid.uuid5(namespace, name))


def random_uuid() -> str:
    """Generate a random UUIDv4 string."""

    return str(uuid.uuid4())
