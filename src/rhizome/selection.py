"""Ephemeral selection over response outline projections."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Iterable, List, Optional, Tuple

from rhizome.projection.response_outline import OutlineNode


_PREDICATE_PATTERN = re.compile(r"^content\s*~=\s*(?P<value>.+)$")

_SURFACE_ALIASES = {
    "outline": "response-outline",
    "response-outline": "response-outline",
    "response_outline": "response-outline",
}


_VALID_KINDS = {
    "section",
    "heading",
    "paragraph",
    "list",
    "list_item",
    "codeblock",
    "blockquote",
}


@dataclass(frozen=True)
class SelectionEntry:
    kind: str
    path: List[int]
    payload: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "kind": self.kind,
            "path": self.path,
            "payload": self.payload,
        }


@dataclass(frozen=True)
class Selection:
    selector: str
    response_id: str
    entries: List[SelectionEntry]

    def to_dict(self) -> dict:
        return {
            "selection_type": "response_outline",
            "selector": self.selector,
            "response_id": self.response_id,
            "entries": [entry.to_dict() for entry in self.entries],
        }


def selection_path(workspace_root: Path) -> Path:
    return workspace_root / "tmp" / "selection.json"


def save_selection(workspace_root: Path, selection: Selection) -> Path:
    path = selection_path(workspace_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(selection.to_dict(), indent=2), encoding="utf-8")
    return path


def load_selection(workspace_root: Path) -> Optional[dict]:
    path = selection_path(workspace_root)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def build_outline_selection(response_id: str, root: OutlineNode, selector: str) -> Selection:
    selector = selector.strip()
    if not selector:
        raise ValueError("selection cannot be empty")
    surface, path = _strip_surface_prefix(selector)
    if surface is not None:
        canonical = _SURFACE_ALIASES.get(surface)
        if canonical != "response-outline":
            raise ValueError(f"unknown selection surface: {surface}")
        selector_path = path.strip()
    else:
        selector_path = selector
    entries = _select_by_path(root, selector_path)
    return Selection(selector=selector, response_id=response_id, entries=entries)


class _PayloadPredicate:
    def __init__(self, kind: str, value: str, regex_flags: int = 0) -> None:
        self.kind = kind
        self.value = value
        self.regex_flags = regex_flags
        self._compiled: Optional[re.Pattern[str]] = None

    def matches(self, payload: str) -> bool:
        if self.kind == "substring":
            return self.value.lower() in payload.lower()
        if self._compiled is None:
            self._compiled = re.compile(self.value, self.regex_flags)
        return bool(self._compiled.search(payload))


def _strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("\"", "'"):
        return value[1:-1]
    return value


def _select_by_path(root: OutlineNode, selector: str) -> List[SelectionEntry]:
    steps = _parse_path(selector)
    nodes = [(root, [])]
    for axis, kind, index, predicate in steps:
        nodes = _apply_step(nodes, axis, kind, index, predicate)
        if not nodes:
            return []
    return [SelectionEntry(kind=node.kind, path=path, payload=node.payload) for node, path in nodes]


def _parse_path(selector: str) -> List[Tuple[str, Optional[str], Optional[int], Optional[_PayloadPredicate]]]:
    steps: List[Tuple[str, Optional[str], Optional[int], Optional[_PayloadPredicate]]] = []
    idx = 0
    axis = "child"
    if selector.startswith("//"):
        axis = "descendant"
        idx = 2
    elif selector.startswith("/"):
        idx = 1
    while idx < len(selector):
        if selector.startswith("//", idx):
            axis = "descendant"
            idx += 2
            continue
        if selector[idx] == "/":
            axis = "child"
            idx += 1
            continue
        kind: Optional[str] = None
        if selector[idx] == "*":
            kind = "*"
            idx += 1
        elif selector[idx] == "[":
            kind = "*"
        else:
            kind_match = re.match(r"[a-z_]+", selector[idx:])
            if not kind_match:
                raise ValueError(f"invalid selector syntax: {selector}")
            kind = kind_match.group(0)
            if kind not in _VALID_KINDS:
                raise ValueError(f"unknown selection kind: {kind}")
            idx += len(kind)
        index = None
        predicate = None
        if idx < len(selector) and selector[idx] == "[":
            end = selector.find("]", idx)
            if end == -1:
                raise ValueError(f"invalid selector syntax: {selector}")
            raw_index = selector[idx + 1 : end].strip()
            if raw_index.isdigit():
                index = int(raw_index)
            else:
                predicate = _parse_payload_predicate(raw_index)
            idx = end + 1
        steps.append((axis, kind, index, predicate))
        axis = "child"
    if not steps:
        raise ValueError("selection cannot be empty")
    return steps


def _strip_surface_prefix(selector: str) -> Tuple[Optional[str], str]:
    match = re.match(r"^(?P<surface>[a-z_][a-z0-9_-]*):(.*)$", selector)
    if not match:
        return None, selector
    surface = match.group("surface")
    path = match.group(2).strip()
    if not path:
        raise ValueError("selection cannot be empty")
    return surface, path


def _apply_step(
    nodes: List[Tuple[OutlineNode, List[int]]],
    axis: str,
    kind: Optional[str],
    index: Optional[int],
    predicate: Optional[_PayloadPredicate],
) -> List[Tuple[OutlineNode, List[int]]]:
    candidates: List[Tuple[OutlineNode, List[int]]] = []
    if axis == "child":
        for node, path in nodes:
            if node.payload is not None:
                continue
            for child_index, child in enumerate(node.children, start=1):
                if kind in (None, "*") or child.kind == kind:
                    candidates.append((child, path + [child_index]))
    else:
        for node, path in nodes:
            for descendant, descendant_path in _descendants(node, path):
                if kind in (None, "*") or descendant.kind == kind:
                    candidates.append((descendant, descendant_path))
    if predicate is not None:
        candidates = [
            (node, path)
            for node, path in candidates
            if node.payload is not None and predicate.matches(node.payload)
        ]
    if index is None:
        return candidates
    if index < 1 or index > len(candidates):
        raise ValueError(f"selection index out of range: {index}")
    return [candidates[index - 1]]


def _descendants(node: OutlineNode, path: List[int]) -> Iterable[Tuple[OutlineNode, List[int]]]:
    if node.payload is not None:
        return []
    nodes: List[Tuple[OutlineNode, List[int]]] = []
    for idx, child in enumerate(node.children, start=1):
        child_path = path + [idx]
        nodes.append((child, child_path))
        if child.payload is None:
            nodes.extend(_descendants(child, child_path))
    return nodes


def _parse_payload_predicate(raw_predicate: str) -> _PayloadPredicate:
    match = _PREDICATE_PATTERN.match(raw_predicate)
    if not match:
        raise ValueError(f"invalid selector predicate: {raw_predicate}")
    raw_value = match.group("value").strip()
    if raw_value.startswith("/"):
        if raw_value == "/":
            raise ValueError(f"invalid selector predicate: {raw_predicate}")
        last = raw_value.rfind("/")
        if last == 0:
            raise ValueError(f"invalid selector predicate: {raw_predicate}")
        pattern = raw_value[1:last]
        flags_text = raw_value[last + 1 :]
        if not pattern:
            raise ValueError(f"invalid selector predicate: {raw_predicate}")
        flags = 0
        for flag in flags_text:
            if flag == "i":
                flags |= re.IGNORECASE
            elif flag == "m":
                flags |= re.MULTILINE
            elif flag == "s":
                flags |= re.DOTALL
            elif flag:
                raise ValueError(f"invalid selector predicate flag: {flag}")
        return _PayloadPredicate("regex", pattern, flags)
    value = _strip_quotes(raw_value)
    if not value:
        raise ValueError(f"invalid selector predicate: {raw_predicate}")
    return _PayloadPredicate("substring", value)
