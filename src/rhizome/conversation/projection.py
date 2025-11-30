"""Conversation projection utilities.

Parses exported conversation transcripts into deterministic Rhizome events.
"""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, List, Literal, Sequence

from rhizome.projection.identity import anchor_uuid, tag_for_origin
from rhizome.projection.metadata import validate_projection_hints, validate_projection_metadata

Role = Literal["user", "assistant", "system"]


@dataclass(frozen=True)
class Message:
    """Single utterance extracted from a transcript."""

    role: Role
    content: str
    turn_index: int
    projection_uuid: str


class UnknownRoleError(ValueError):
    """Raised when a heading cannot be mapped to a known role."""


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


_ROLE_PATTERN = re.compile(r"^(####\s+)?(?P<label>You|ChatGPT|Assistant|System):\s*$", re.IGNORECASE)
_ROLE_MAP = {
    "you": "user",
    "chatgpt": "assistant",
    "assistant": "assistant",
    "system": "system",
}


def parse_transcript(path: Path) -> List[Message]:
    """Parse a transcript markdown file into ordered messages."""

    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    messages: List[Message] = []
    current_role: Role | None = None
    current_lines: List[str] = []
    turn_index = 0
    path_str = path.as_posix()

    def flush() -> None:
        nonlocal turn_index
        if current_role is None:
            return
        content = "\n".join(current_lines)
        projection_uuid = anchor_uuid("conversation", path_str, str(turn_index))
        messages.append(
            Message(
                role=current_role,
                content=content,
                turn_index=turn_index,
                projection_uuid=projection_uuid,
            )
        )
        turn_index += 1

    for line in lines:
        match = _ROLE_PATTERN.match(line)
        if match:
            label = match.group("label")
            mapped = _ROLE_MAP.get(label.lower())
            if mapped is None:
                raise UnknownRoleError(f"Unknown role heading: {label}")
            flush()
            current_role = mapped  # type: ignore[assignment]
            current_lines = []
            continue
        if re.match(r"^(####\s+)?[A-Za-z]+:\s*$", line):
            raise UnknownRoleError(f"Unknown role heading: {line}")
        current_lines.append(line)

    flush()
    if not messages:
        raise ValueError("no messages found in transcript")
    return messages


def _conversation_namespace(path: str) -> uuid.UUID:
    return uuid.uuid5(uuid.NAMESPACE_URL, f"rhizome:conversation:{path}")


def _event_metadata(path: str, anchor: str, uuid_hint: str) -> dict:
    projection = {"origin": "conversation", "path": path, "anchor": anchor, "uuid": uuid_hint}
    validation = validate_projection_metadata(projection, canonical_origin_key="origin")
    if validation.errors:
        details = "; ".join(f"{err.path}: {err.message}" for err in validation.errors)
        raise ValueError(f"invalid conversation projection metadata: {details}")
    return {"projection": validation.value}


def _projection_hints(path: str, anchor: str, uuid_hint: str) -> dict:
    hints = {"source": "conversation", "path": path, "anchor": anchor, "uuid": uuid_hint}
    validation = validate_projection_hints(hints)
    if validation.errors:
        details = "; ".join(f"{err.path}: {err.message}" for err in validation.errors)
        raise ValueError(f"invalid conversation projection hints: {details}")
    return validation.value


def _append_message_event(msg: Message, path: str, ts: str, ns: uuid.UUID) -> dict:
    event_id = str(uuid.uuid5(ns, f"event:append_message:{msg.turn_index}:{msg.role}"))
    return {
        "id": event_id,
        "ts": ts,
        "type": "append_message",
        "actor": "conversation_projection",
        "context": path,
        "metadata": _event_metadata(path, str(msg.turn_index), msg.projection_uuid),
        "payload": {"role": msg.role, "content": msg.content},
    }


def _node_event(msg: Message, path: str, ts: str, ns: uuid.UUID) -> dict:
    node_id = str(msg.projection_uuid)
    projection_hints = _projection_hints(path, str(msg.turn_index), msg.projection_uuid)
    tags = [tag_for_origin("conversation"), f"role:{msg.role}"]
    event_id = str(uuid.uuid5(ns, f"event:node_created:{msg.turn_index}:{msg.role}"))
    return {
        "id": event_id,
        "ts": ts,
        "type": "node_created",
        "actor": "conversation_projection",
        "context": path,
        "metadata": _event_metadata(path, str(msg.turn_index), msg.projection_uuid),
        "payload": {
            "node": {
                "type": "annotation",
                "id": node_id,
                "name": None,
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": msg.content},
                "meta": {
                    "tags": tags,
                    "projection_hints": projection_hints,
                    "order": {"position": msg.turn_index},
                },
            }
        },
    }


def _edge_event(prev: Message, curr: Message, path: str, ts: str, ns: uuid.UUID) -> dict:
    anchor = str(curr.turn_index)
    edge_uuid = anchor_uuid("conversation", path, f"{prev.turn_index}->{curr.turn_index}")
    event_id = str(uuid.uuid5(ns, f"event:edge_created:{prev.turn_index}:{curr.turn_index}"))
    projection = _event_metadata(path, anchor, curr.projection_uuid)["projection"]
    return {
        "id": event_id,
        "ts": ts,
        "type": "edge_created",
        "actor": "conversation_projection",
        "context": path,
        "metadata": {"projection": projection},
        "payload": {
            "edge": {
                "id": edge_uuid,
                "type": "semantic",
                "from": prev.projection_uuid,
                "to": curr.projection_uuid,
                "role": "next",
                "projection": projection,
            }
        },
    }


def project_transcript(
    path: Path,
    *,
    mode: Literal["events", "structural"] = "events",
) -> List[dict]:
    """Project a transcript into deterministic events."""

    messages = parse_transcript(path)
    ts = _now_iso()
    path_str = path.as_posix()
    ns = _conversation_namespace(path_str)

    if mode == "events":
        return [_append_message_event(msg, path_str, ts, ns) for msg in messages]

    events: List[dict] = []
    for msg in messages:
        events.append(_node_event(msg, path_str, ts, ns))

    for prev, curr in zip(messages, messages[1:]):
        events.append(_edge_event(prev, curr, path_str, ts, ns))

    return events


def deterministic_events(messages: Sequence[Message], path: str, mode: Literal["events", "structural"]) -> Iterable[dict]:
    """Helper for tests to generate events from message objects directly."""

    ts = _now_iso()
    ns = _conversation_namespace(path)
    if mode == "events":
        for msg in messages:
            yield _append_message_event(msg, path, ts, ns)
    else:
        prev: Message | None = None
        for msg in messages:
            yield _node_event(msg, path, ts, ns)
            if prev:
                yield _edge_event(prev, msg, path, ts, ns)
            prev = msg
