"""Minimal Reasoning Bus event log implementation.

This module provides a thin, deterministic append-only log for events
conforming to ``schema/event.md`` (Schema v0). It focuses on:

- canonical envelope validation for events
- hash chaining via ``prev`` and ``hash`` fields
- append and replay operations over a JSONL file

The goal is to be simple but correct so higher-level reducers can build on
this without re-implementing log semantics.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Optional

import json


EventDict = Dict[str, object]


@dataclass
class EventLogEntry:
    """In-memory representation of a single event log entry.

    The structure mirrors the Schema v0 event envelope, but we treat the
    payload as an opaque mapping so that higher layers can evolve
    independently of the log mechanics.
    """

    id: str
    ts: str
    type: str
    actor: Optional[str] = None
    context: Optional[str] = None
    metadata: Optional[Dict[str, object]] = None
    prev: Optional[str] = None
    hash: str = ""
    payload: Dict[str, object] = field(default_factory=dict)
    line_number: Optional[int] = field(default=None, compare=False, repr=False)
    source_path: Optional[Path] = field(default=None, compare=False, repr=False)

    @classmethod
    def from_dict(cls, raw: EventDict) -> "EventLogEntry":
        """Validate and construct an :class:`EventLogEntry` from a mapping.

        This performs lightweight structural validation: it ensures all
        required keys are present and that their types are compatible with
        the Schema v0 envelope. It deliberately avoids deep validation of
        the payload so upstream schema changes remain decoupled.
        """

        missing = [k for k in ("id", "ts", "type", "payload") if k not in raw]
        if missing:
            raise ValueError(f"event missing required keys: {missing}")

        return cls(
            id=str(raw["id"]),
            ts=str(raw["ts"]),
            type=str(raw["type"]),
            actor=str(raw["actor"]) if raw.get("actor") is not None else None,
            context=str(raw["context"]) if raw.get("context") is not None else None,
            metadata=dict(raw["metadata"]) if isinstance(raw.get("metadata"), dict) else None,
            prev=str(raw["prev"]) if raw.get("prev") is not None else None,
            hash=str(raw.get("hash", "")),
            payload=dict(raw["payload"]),
        )

    def to_dict(self) -> EventDict:
        """Render the event back to a serializable dictionary.

        Fields are emitted in a stable key order so that hashing and
        downstream tools can rely on deterministic serialization.
        """

        data = {
            "id": self.id,
            "ts": self.ts,
            "type": self.type,
            "actor": self.actor,
            "context": self.context,
            "prev": self.prev,
            "hash": self.hash,
            "payload": self.payload,
        }
        if self.metadata is not None:
            data["metadata"] = self.metadata
        return data


ALLOWED_EVENT_TYPES: List[str] = [
    "node_created",
    "node_updated",
    "node_deleted",
    "edge_created",
    "edge_deleted",
    "meta_attached",
    "meta_detached",
    "annotation_created",
    "annotation_updated",
    "annotation_deleted",
    "annotation_reordered",
    "cell_created",
    "cell_updated",
    "cell_deleted",
    "cell_executed",
    "append_message",
    "prompt_captured",
    "response_captured",
    "diagnostic_created",
    # Projection/chunk events (draft)
    "chunk_created",
    "chunk_replaced",
]


def _canonical_bytes(event: EventDict) -> bytes:
    """Return a canonical byte representation of an event for hashing.

    We use JSON with sorted keys and no extra whitespace to keep things
    stable across runs and implementations.
    """

    return json.dumps(event, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )


def compute_hash(event: EventLogEntry) -> str:
    """Compute the SHA-256 hash of an event in its canonical form."""

    data = event.to_dict().copy()
    # The hash is defined over the envelope without the ``hash`` field set.
    data["hash"] = ""
    return sha256(_canonical_bytes(data)).hexdigest()


def append_events(path: Path, events: Iterable[EventDict]) -> List[EventLogEntry]:
    """Append one or more raw events to a JSONL log.

    This function:

    - loads the last event (if any) to compute the ``prev`` hash
    - normalizes each input mapping to an :class:`EventLogEntry`
    - assigns ``prev`` and ``hash`` fields in sequence
    - appends canonical JSON lines to ``path``

    It returns the in-memory :class:`EventLogEntry` instances that were
    written.
    """

    path.parent.mkdir(parents=True, exist_ok=True)

    last_hash: Optional[str] = None
    if path.exists():
        for existing in replay_events(path):
            last_hash = existing.hash

    written: List[EventLogEntry] = []
    with path.open("a", encoding="utf-8") as f:
        for raw in events:
            entry = EventLogEntry.from_dict(raw)

            if entry.type not in ALLOWED_EVENT_TYPES:
                raise ValueError(f"unknown event type: {entry.type}")

            entry.prev = last_hash
            entry.hash = compute_hash(entry)
            last_hash = entry.hash

            line = json.dumps(entry.to_dict(), ensure_ascii=False)
            f.write(line + "\n")
            written.append(entry)

    return written


def replay_events(path: Path) -> Iterator[EventLogEntry]:
    """Replay events from a JSONL log in order.

    This yields :class:`EventLogEntry` objects. It performs basic integrity
    checking: each event's ``prev`` field must match the hash of the
    preceding event in the file, if present, and each ``hash`` must match the
    recomputed canonical hash.
    """

    if not path.exists():
        # Empty iterator when the log does not exist.
        return iter(())

    def _iter() -> Iterator[EventLogEntry]:
        previous_hash: Optional[str] = None
        with path.open("r", encoding="utf-8") as f:
            for line_number, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue
                raw: EventDict = json.loads(line)
                entry = EventLogEntry.from_dict(raw)
                entry.line_number = line_number
                entry.source_path = path

                if previous_hash is not None and entry.prev != previous_hash:
                    raise ValueError(
                        f"hash chain break at line {line_number}: prev="
                        f"{entry.prev!r} expected {previous_hash!r}"
                    )

                computed = compute_hash(entry)
                if entry.hash != computed:
                    raise ValueError(
                        f"hash mismatch at line {line_number}: {entry.hash!r} != {computed!r}"
                    )

                previous_hash = entry.hash
                yield entry

    return _iter()


def deterministic_events(events: Iterable[EventLogEntry]) -> List[EventLogEntry]:
    """Return events sorted deterministically by timestamp then id."""

    return sorted(list(events), key=lambda e: (e.ts, e.id))
