"""Ephemeral selection over response outline projections."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Iterable, List, Optional, Tuple

from rhizome.projection.response_outline import OutlineNode, iter_outline_nodes


_KIND_PATTERN = re.compile(r"^(?P<kind>[a-z_]+)(?P<predicate>\?)?:(?P<value>.+)$")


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
    kind_query = _parse_kind_query(selector)
    if kind_query is not None:
        kind, value, semantic = kind_query
        entries = _select_by_kind(root, kind, value, semantic)
        return Selection(selector=selector, response_id=response_id, entries=entries)
    entries = _select_by_path(root, selector)
    return Selection(selector=selector, response_id=response_id, entries=entries)


def _parse_kind_query(selector: str) -> Optional[Tuple[str, str, bool]]:
    if ":" not in selector:
        return None
    match = _KIND_PATTERN.match(selector)
    if not match:
        prefix = selector.split(":", 1)[0].strip().rstrip("?")
        if prefix and prefix not in _VALID_KINDS:
            raise ValueError(f"unknown selection kind: {prefix}")
        return None
    kind = match.group("kind")
    value = match.group("value").strip()
    semantic = bool(match.group("predicate"))
    if kind not in _VALID_KINDS:
        raise ValueError(f"unknown selection kind: {kind}")
    value = _strip_quotes(value)
    if not value:
        raise ValueError("selection value cannot be empty")
    return kind, value, semantic


def _strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("\"", "'"):
        return value[1:-1]
    return value


def _select_by_kind(root: OutlineNode, kind: str, value: str, semantic: bool) -> List[SelectionEntry]:
    matches = _match_by_payload(_iter_nodes(root), kind, value, semantic)
    return [SelectionEntry(kind=node.kind, path=path, payload=node.payload) for path, node in matches]


def _match_by_payload(
    candidates: Iterable[Tuple[List[int], OutlineNode]], kind: str, value: str, semantic: bool
) -> List[Tuple[List[int], OutlineNode]]:
    needle = value.strip().lower()
    matches: List[Tuple[List[int], OutlineNode]] = []
    for path, node in candidates:
        if node.kind != kind:
            continue
        if node.payload is None:
            continue
        haystack = node.payload.lower()
        if (needle in haystack) if semantic else (needle == haystack):
            matches.append((path, node))
    return matches


def _select_by_path(root: OutlineNode, selector: str) -> List[SelectionEntry]:
    steps = _parse_path(selector)
    nodes = [(root, [])]
    for axis, kind, index in steps:
        nodes = _apply_step(nodes, axis, kind, index)
        if not nodes:
            return []
    return [SelectionEntry(kind=node.kind, path=path, payload=node.payload) for node, path in nodes]


def _parse_path(selector: str) -> List[Tuple[str, str, Optional[int]]]:
    steps: List[Tuple[str, str, Optional[int]]] = []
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
        kind_match = re.match(r"[a-z_]+", selector[idx:])
        if not kind_match:
            raise ValueError(f"invalid selector syntax: {selector}")
        kind = kind_match.group(0)
        if kind not in _VALID_KINDS:
            raise ValueError(f"unknown selection kind: {kind}")
        idx += len(kind)
        index = None
        if idx < len(selector) and selector[idx] == "[":
            end = selector.find("]", idx)
            if end == -1:
                raise ValueError(f"invalid selector syntax: {selector}")
            raw_index = selector[idx + 1 : end].strip()
            if not raw_index.isdigit():
                raise ValueError(f"invalid selector index: {raw_index}")
            index = int(raw_index)
            idx = end + 1
        steps.append((axis, kind, index))
        axis = "child"
    if not steps:
        raise ValueError("selection cannot be empty")
    return steps


def _apply_step(
    nodes: List[Tuple[OutlineNode, List[int]]], axis: str, kind: str, index: Optional[int]
) -> List[Tuple[OutlineNode, List[int]]]:
    candidates: List[Tuple[OutlineNode, List[int]]] = []
    if axis == "child":
        for node, path in nodes:
            if node.payload is not None:
                continue
            for child_index, child in enumerate(node.children, start=1):
                if child.kind == kind:
                    candidates.append((child, path + [child_index]))
    else:
        for node, path in nodes:
            for descendant, descendant_path in _descendants(node, path):
                if descendant.kind == kind:
                    candidates.append((descendant, descendant_path))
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


def _iter_nodes(root: OutlineNode) -> Iterable[Tuple[List[int], OutlineNode]]:
    for path, node in iter_outline_nodes(root):
        if not path:
            continue
        yield path, node
