"""ID utilities for stable and random UUID generation.

Legacy import surface for identity helpers; prefer ``rhizome.identity`` for new
call sites so UUID generation remains centralized.
"""

from __future__ import annotations

from rhizome.identity import (
    CONTENT_NAMESPACE,
    URL_NAMESPACE,
    content_hash_uuid,
    derive_namespace,
    namespace_from_url,
    random_uuid,
    stable_uuid,
)

__all__ = [
    "CONTENT_NAMESPACE",
    "URL_NAMESPACE",
    "content_hash_uuid",
    "derive_namespace",
    "namespace_from_url",
    "random_uuid",
    "stable_uuid",
]
