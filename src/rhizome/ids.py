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


def content_hash_uuid(content: str) -> str:
    """Generate a deterministic UUID based on content hash (SHA-1).
    
    Uses a custom namespace for content hashing.
    """
    # Namespace for content-based IDs (arbitrary constant UUID)
    CONTENT_NAMESPACE = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")  # NameSpace_DNS as placeholder
    return str(uuid.uuid5(CONTENT_NAMESPACE, content))
