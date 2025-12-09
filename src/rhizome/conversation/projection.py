"""Conversation projection utilities.

Parses exported conversation transcripts into deterministic Rhizome events.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, List, Literal, Sequence

from rhizome.identity import UUID, namespace_from_url, stable_uuid
from rhizome.projection.identity import anchor_uuid, tag_for_origin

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


def _conversation_namespace(path: str) -> UUID:
    return namespace_from_url(f"rhizome:conversation:{path}")


def _projection_metadata(path: str, turn_index: int, projection_uuid: str) -> dict:
    """Build the projection metadata block shared by events and structural bundles."""

    return {
        "source": "conversation",
        "path": path,
        "projection_type": "conversation",
        "projection_order": turn_index,
        "projection_id": projection_uuid,
    }



def _append_message_event(msg: Message, path: str, ts: str, ns: UUID) -> dict:
    event_id = stable_uuid(ns, f"event:append_message:{msg.turn_index}:{msg.role}")
    projection = _projection_metadata(path, msg.turn_index, msg.projection_uuid)
    projection_with_source = {**projection, "projection_source": path}
    return {
        "id": event_id,
        "ts": ts,
        "type": "append_message",
        "actor": "conversation_projection",
        "context": path,
        "metadata": {"projection": projection_with_source},
        "payload": {"role": msg.role, "content": msg.content},
    }


def _structural_node(msg: Message, path: str) -> dict:
    projection = _projection_metadata(path, msg.turn_index, msg.projection_uuid)
    return {
        "id": msg.projection_uuid,
        "type": "annotation",
        "annotation_type": "conversation_message",
        "metadata": {
            "role": msg.role,
            "projection": projection,
            "tags": [tag_for_origin("conversation"), f"role:{msg.role}"],
        },
        "body": {"content": msg.content},
    }


def _structural_edge(prev: Message, curr: Message, path: str) -> dict:
    projection = {
        "projection_type": "conversation",
        "projection_source": path,
    }
    return {
        "id": anchor_uuid("conversation", path, f"{prev.turn_index}->{curr.turn_index}"),
        "type": "semantic",
        "semantic_type": "next",
        "from": prev.projection_uuid,
        "to": curr.projection_uuid,
        "metadata": {"projection": projection},
    }



def project_transcript(
    path: Path,
    *,
    mode: Literal["events", "structural"] = "events",
) -> dict | List[dict]:
    """Project a transcript into deterministic events or a structural bundle."""

    messages = parse_transcript(path)
    ts = _now_iso()
    path_str = path.as_posix()
    ns = _conversation_namespace(path_str)

    if mode == "events":
        return [_append_message_event(msg, path_str, ts, ns) for msg in messages]

    nodes = [_structural_node(msg, path_str) for msg in messages]
    edges = [_structural_edge(prev, curr, path_str) for prev, curr in zip(messages, messages[1:])]
    return {
        "nodes": nodes,
        "edges": edges,
        "metadata": {
            "projection_type": "conversation",
            "projection_source": path_str,
        },
    }


def deterministic_events(messages: Sequence[Message], path: str, mode: Literal["events", "structural"]) -> Iterable[dict]:
    """Helper for tests to generate events from message objects directly."""

    ts = _now_iso()
    ns = _conversation_namespace(path)
    if mode == "events":
        for msg in messages:
            yield _append_message_event(msg, path, ts, ns)
    else:
        raise ValueError("structural mode produces a bundle mapping rather than event envelopes")
