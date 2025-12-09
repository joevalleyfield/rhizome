"""Central seam for UUID-backed identity helpers.

This module is the single entry point for generating Rhizome node and event
identifiers. It intentionally wraps uuid4/uuid5 usage so call sites do not
reach for the ``uuid`` module directly, keeping behavior stable and centralized.
"""

from __future__ import annotations

import uuid
from uuid import UUID

# Stable namespace used for URL-derived IDs.
URL_NAMESPACE: UUID = uuid.NAMESPACE_URL

# Namespace for content-based IDs (matches the prior placeholder constant).
CONTENT_NAMESPACE: UUID = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")


def random_uuid() -> str:
    """Generate a random UUIDv4 string."""

    return str(uuid.uuid4())


def stable_uuid(namespace: UUID, name: str) -> str:
    """Generate a deterministic UUIDv5 string for a namespace/name pair."""

    return str(uuid.uuid5(namespace, name))


def namespace_from_url(name: str) -> UUID:
    """Derive a UUID namespace from a URL-style seed."""

    return uuid.uuid5(URL_NAMESPACE, name)


def derive_namespace(parent: UUID, name: str) -> UUID:
    """Derive a child namespace from a parent namespace + name."""

    return uuid.uuid5(parent, name)


def content_hash_uuid(content: str) -> str:
    """Generate a deterministic UUID based on content hash."""

    return str(uuid.uuid5(CONTENT_NAMESPACE, content))
