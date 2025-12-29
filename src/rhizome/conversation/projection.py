"""Conversation projection utilities.

Parses exported conversation transcripts into deterministic Rhizome events.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, List, Literal, Sequence

from rhizome.identity import UUID, namespace_from_url, stable_uuid
from rhizome.projection.identity import anchor_uuid, tag_for_origin

Role = Literal["user", "assistant", "system", "tool"]


@dataclass(frozen=True)
class Message:
    """Single utterance extracted from a transcript."""

    role: Role
    content: str
    turn_index: int
    projection_uuid: str


@dataclass(frozen=True)
class ConversationParseError(ValueError):
    """Parse error that tracks source location for diagnostics."""

    path: str
    line: int | None
    message: str
    context: Sequence[tuple[int, str]]

    def __str__(self) -> str:
        if self.line is None:
            return f"{self.path}: {self.message}"
        return f"{self.path}:{self.line}: {self.message}"

    def format_context(self) -> str:
        if not self.context or self.line is None:
            return ""
        width = max(len(str(num)) for num, _ in self.context)
        lines = []
        for num, text in self.context:
            marker = ">" if num == self.line else " "
            lines.append(f"{marker} {str(num).rjust(width)} | {text}")
        return "\n".join(lines)


class UnknownRoleError(ConversationParseError):
    """Raised when a heading cannot be mapped to a known role."""


def _context_lines(lines: Sequence[str], line_number: int, radius: int = 1) -> List[tuple[int, str]]:
    start = max(1, line_number - radius)
    end = min(len(lines), line_number + radius)
    return [(idx, lines[idx - 1]) for idx in range(start, end + 1)]


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


_ROLE_PATTERN = re.compile(
    r"^(####\s+)?(?P<label>You|User|ChatGPT|Assistant|System|Tool):\s*$",
    re.IGNORECASE,
)
_ROLE_MAP = {
    "you": "user",
    "user": "user",
    "chatgpt": "assistant",
    "assistant": "assistant",
    "system": "system",
    "tool": "tool",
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

    for _line_number, line in enumerate(lines, start=1):
        match = _ROLE_PATTERN.match(line)
        if match:
            label = match.group("label")
            mapped = _ROLE_MAP[label.lower()]
            flush()
            current_role = mapped  # type: ignore[assignment]
            current_lines = []
            continue
        current_lines.append(line)

    flush()
    if not messages:
        raise ConversationParseError(
            path=path_str,
            line=None,
            message="no messages found in transcript",
            context=(),
        )
    return messages


def _load_openai_json(path: Path) -> object:
    """Load an OpenAI-style JSON export with error context."""

    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConversationParseError(path=path.as_posix(), line=None, message=str(exc), context=()) from exc

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        context_lines = _context_lines(raw_text.splitlines(), exc.lineno)
        raise ConversationParseError(
            path=path.as_posix(),
            line=exc.lineno,
            message=f"invalid JSON: {exc.msg}",
            context=context_lines,
        ) from exc
    return payload


def _raise_pointer(path: Path, message: str, pointer: str | None = None) -> None:
    prefix = f"{pointer}: " if pointer else ""
    raise ConversationParseError(
        path=path.as_posix(),
        line=None,
        message=f"{prefix}{message}",
        context=(),
    )


def _conversation_path(base_path: str, conversation: dict, index: int) -> str:
    conv_id = conversation.get("id")
    if isinstance(conv_id, str) and conv_id:
        return f"{base_path}::conversation={conv_id}"
    return f"{base_path}::conversation_index={index}"


def _parse_openai_conversation(
    conversation: object,
    *,
    path: Path,
    pointer_prefix: str,
    conversation_path: str,
) -> List[Message]:
    def pointer_for(field: str | None) -> str:
        if not field:
            return pointer_prefix
        return f"{pointer_prefix}.{field}"

    def raise_pointer(message: str, pointer: str | None = None) -> None:
        _raise_pointer(path, message, pointer_for(pointer))

    if not isinstance(conversation, dict):
        raise_pointer("conversation entry must be a mapping", None)

    mapping = conversation.get("mapping")
    current_node = conversation.get("current_node")
    if not isinstance(mapping, dict):
        raise_pointer("must be a mapping", "mapping")
    if not isinstance(current_node, str):
        raise_pointer("must be a string", "current_node")

    path_nodes: List[str] = []
    cursor = current_node
    while cursor is not None:
        node = mapping.get(cursor)
        if not isinstance(node, dict):
            raise_pointer(f"missing node '{cursor}'", "mapping")
        path_nodes.append(cursor)
        parent = node.get("parent")
        if parent is None:
            break
        if not isinstance(parent, str):
            raise_pointer(
                f"node '{cursor}' parent must be string or null",
                "mapping",
            )
        cursor = parent
    path_nodes.reverse()

    messages: List[Message] = []
    turn_index = 0
    path_str = conversation_path
    for node_id in path_nodes:
        node = mapping[node_id]
        message = node.get("message")
        if message is None:
            continue
        if not isinstance(message, dict):
            raise_pointer(
                f"node '{node_id}' message must be a mapping",
                "mapping",
            )
        author = message.get("author")
        if not isinstance(author, dict):
            continue
        role = author.get("role")
        if role not in _ROLE_MAP.values():
            continue
        content = message.get("content")
        if not isinstance(content, dict):
            raise_pointer(
                f"node '{node_id}' content must be a mapping",
                "mapping",
            )
        parts = content.get("parts")
        if isinstance(parts, list) and parts:
            normalized_parts: List[str] = []
            for part in parts:
                if isinstance(part, str):
                    normalized_parts.append(part)
                else:
                    normalized_parts.append(json.dumps(part, ensure_ascii=False, sort_keys=True))
            text = "\n".join(normalized_parts)
        else:
            text = json.dumps(content, ensure_ascii=False, sort_keys=True)
        projection_uuid = anchor_uuid("conversation", path_str, str(turn_index))
        messages.append(
            Message(
                role=role,
                content=text,
                turn_index=turn_index,
                projection_uuid=projection_uuid,
            )
        )
        turn_index += 1

    if not messages:
        raise_pointer("no messages found in OpenAI export", None)
    return messages


def parse_openai_json(path: Path) -> List[Message]:
    """Parse an OpenAI-style JSON export into ordered messages."""

    payload = _load_openai_json(path)

    if not isinstance(payload, list) or not payload:
        _raise_pointer(path, "OpenAI export must be a non-empty list of conversations")
    if len(payload) != 1:
        _raise_pointer(path, "OpenAI export must include exactly one conversation")

    base_path = path.as_posix()
    conversation = payload[0]
    conversation_path = base_path
    return _parse_openai_conversation(
        conversation,
        path=path,
        pointer_prefix="conversation[0]",
        conversation_path=conversation_path,
    )


def parse_openai_json_bundle(path: Path) -> List[tuple[str, List[Message]]]:
    """Parse an OpenAI-style JSON export into per-conversation message lists."""

    payload = _load_openai_json(path)

    if not isinstance(payload, list) or not payload:
        _raise_pointer(path, "OpenAI export must be a non-empty list of conversations")

    base_path = path.as_posix()
    conversations: List[tuple[str, List[Message]]] = []
    use_base_path = len(payload) == 1
    for index, conversation in enumerate(payload):
        if not isinstance(conversation, dict):
            _raise_pointer(path, "conversation entry must be a mapping", f"conversation[{index}]")
        if use_base_path:
            conversation_path = base_path
        else:
            conversation_path = _conversation_path(base_path, conversation, index)
        messages = _parse_openai_conversation(
            conversation,
            path=path,
            pointer_prefix=f"conversation[{index}]",
            conversation_path=conversation_path,
        )
        conversations.append((conversation_path, messages))
    return conversations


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
    """Project a markdown transcript into deterministic events or a structural bundle."""

    messages = parse_transcript(path)
    ts = _now_iso()
    path_str = path.as_posix()
    ns = _conversation_namespace(path_str)

    if mode == "events":
        return [_append_message_event(msg, path_str, ts, ns) for msg in messages]

    nodes = [_structural_node(msg, path_str) for msg in messages]
    edges = [
        _structural_edge(prev, curr, path_str)
        for prev, curr in zip(messages, messages[1:], strict=False)
    ]
    return {
        "nodes": nodes,
        "edges": edges,
        "metadata": {
            "projection_type": "conversation",
            "projection_source": path_str,
        },
    }


def project_openai_json(
    path: Path,
    *,
    mode: Literal["events", "structural"] = "events",
) -> dict | List[dict]:
    """Project an OpenAI JSON transcript into deterministic events or a structural bundle."""

    conversations = parse_openai_json_bundle(path)
    path_str = path.as_posix()

    if mode == "events":
        return openai_bundle_events(conversations)

    nodes: List[dict] = []
    edges: List[dict] = []
    for conversation_path, messages in conversations:
        nodes.extend(_structural_node(msg, conversation_path) for msg in messages)
        edges.extend(
            _structural_edge(prev, curr, conversation_path)
            for prev, curr in zip(messages, messages[1:], strict=False)
        )
    return {
        "nodes": nodes,
        "edges": edges,
        "metadata": {
            "projection_type": "conversation",
            "projection_source": path_str,
        },
    }


def openai_bundle_events(conversations: Sequence[tuple[str, Sequence[Message]]]) -> List[dict]:
    """Convert parsed OpenAI conversations into deterministic append_message events."""

    ts = _now_iso()
    events: List[dict] = []
    for conversation_path, messages in conversations:
        ns = _conversation_namespace(conversation_path)
        events.extend(_append_message_event(msg, conversation_path, ts, ns) for msg in messages)
    return events


def deterministic_events(messages: Sequence[Message], path: str, mode: Literal["events", "structural"]) -> Iterable[dict]:
    """Helper for tests to generate events from message objects directly."""

    ts = _now_iso()
    ns = _conversation_namespace(path)
    if mode == "events":
        for msg in messages:
            yield _append_message_event(msg, path, ts, ns)
    else:
        raise ValueError("structural mode produces a bundle mapping rather than event envelopes")
