"""Ephemeral selection over response outline projections."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Iterable, List, Optional, Tuple

from rhizome.projection.response_outline import (
    OutlineItem,
    OutlineSection,
    iter_outline_items,
    iter_outline_sections,
)


_SELECTOR_PATTERN = re.compile(
    r"^(?P<kind>section|outline|item)(?P<predicate>\?)?(?P<plus>\+)?:(?P<value>.+)$"
)


@dataclass(frozen=True)
class SelectionEntry:
    kind: str
    section_index: int
    section_title: str
    item_index: Optional[int] = None
    item_type: Optional[str] = None
    item_content: Optional[str] = None
    item_labels: Optional[List[str]] = None

    def to_dict(self) -> dict:
        return {
            "kind": self.kind,
            "section_index": self.section_index,
            "section_title": self.section_title,
            "item_index": self.item_index,
            "item_type": self.item_type,
            "item_content": self.item_content,
            "item_labels": self.item_labels,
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


def build_outline_selection(
    response_id: str, sections: Iterable[OutlineSection], selector: str
) -> Selection:
    kind, value, include_descendants, semantic = _parse_selector(selector)
    section_list = list(sections)
    if not section_list:
        raise ValueError("no outline sections available")
    if kind == "section":
        selection = _select_section(section_list, value, semantic)
        if selection is None:
            return Selection(selector=selector, response_id=response_id, entries=[])
        section_index, section = selection
        entries = [SelectionEntry(kind="section", section_index=section_index, section_title=section.title)]
        entries.extend(_section_items(section_index, section))
        if include_descendants:
            entries.extend(_descendant_items(section_list, section))
        return Selection(selector=selector, response_id=response_id, entries=entries)
    selection = _select_item(section_list, value, semantic)
    if selection is None:
        return Selection(selector=selector, response_id=response_id, entries=[])
    item_index, section_index, section, item = selection
    entries = [
        SelectionEntry(
            kind="item",
            section_index=section_index,
            section_title=section.title,
            item_index=item_index,
            item_type=item.item_type,
            item_content=item.content,
            item_labels=list(item.labels) if item.labels else None,
        )
    ]
    return Selection(selector=selector, response_id=response_id, entries=entries)


def _parse_selector(selector: str) -> Tuple[str, str, bool, bool]:
    raw = selector.strip()
    if not raw:
        raise ValueError("selection cannot be empty")
    if ":" in raw and not _SELECTOR_PATTERN.match(raw):
        prefix = raw.split(":", 1)[0].strip()
        prefix = prefix.rstrip("+").rstrip("?")
        if prefix and prefix not in {"section", "outline", "item"}:
            raise ValueError(f"unknown selection kind: {prefix}")
    include_descendants = False
    semantic = False
    kind = "item"
    value = raw
    match = _SELECTOR_PATTERN.match(raw)
    if match:
        kind = match.group("kind")
        value = match.group("value").strip()
        include_descendants = bool(match.group("plus"))
        semantic = bool(match.group("predicate"))
    if kind == "outline":
        kind = "item"
    if kind == "section" and value.endswith("+"):
        value = value[:-1].strip()
        include_descendants = True
    value = _strip_quotes(value)
    if not value:
        raise ValueError("selection value cannot be empty")
    return kind, value, include_descendants, semantic


def _strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("\"", "'"):
        return value[1:-1]
    return value


def _select_section(
    sections: List[OutlineSection], value: str, semantic: bool
) -> Optional[Tuple[int, OutlineSection]]:
    ordered_sections = iter_outline_sections(sections)
    if value.isdigit():
        index = int(value)
        if index < 1 or index > len(ordered_sections):
            raise ValueError(f"section index out of range: {value}")
        return ordered_sections[index - 1]
    matches = _match_by_label(
        [(idx, section.title) for idx, section in ordered_sections], value, semantic
    )
    if len(matches) == 1:
        index, _ = matches[0]
        for candidate_index, section in ordered_sections:
            if candidate_index == index:
                return candidate_index, section
    if not matches:
        return None
    options = ", ".join(str(idx) for idx, _ in matches)
    raise ValueError(f"ambiguous section label '{value}' (matches: {options})")


def _select_item(
    sections: List[OutlineSection], value: str, semantic: bool
) -> Optional[Tuple[int, int, OutlineSection, OutlineItem]]:
    flattened = iter_outline_items(sections)
    if value.isdigit():
        index = int(value)
        if index < 1 or index > len(flattened):
            raise ValueError(f"outline item index out of range: {value}")
        _, section_index, _, section, item = flattened[index - 1]
        return index, section_index, section, item
    matches = _match_by_label(
        [(entry[0], entry[4].content) for entry in flattened], value, semantic
    )
    if len(matches) == 1:
        index, _ = matches[0]
        for entry in flattened:
            if entry[0] == index:
                _, section_index, _, section, item = entry
                return index, section_index, section, item
    if not matches:
        return None
    options = ", ".join(str(idx) for idx, _ in matches)
    raise ValueError(f"ambiguous outline item label '{value}' (matches: {options})")


def _match_by_label(
    candidates: Iterable[Tuple[int, str]], value: str, semantic: bool
) -> List[Tuple[int, str]]:
    needle = value.strip().lower()
    matches = []
    for index, label in candidates:
        haystack = (label or "").lower()
        if (needle in haystack) if semantic else (needle == haystack):
            matches.append((index, label))
    return matches


def _flatten_items(
    sections: List[OutlineSection],
) -> List[Tuple[int, int, int, OutlineSection, OutlineItem]]:
    return iter_outline_items(sections)


def _section_items(section_index: int, section: OutlineSection) -> List[SelectionEntry]:
    entries: List[SelectionEntry] = []
    for item_index, item in enumerate(section.items, start=1):
        entries.append(
            SelectionEntry(
                kind="item",
                section_index=section_index,
                section_title=section.title,
                item_index=item_index,
                item_type=item.item_type,
                item_content=item.content,
                item_labels=list(item.labels) if item.labels else None,
            )
        )
    return entries


def _descendant_items(sections: List[OutlineSection], target: OutlineSection) -> List[SelectionEntry]:
    entries: List[SelectionEntry] = []
    flattened = iter_outline_items(sections)
    for _, section_index, local_index, section, item in flattened:
        if section is target:
            continue
        if _is_descendant_section(section, target):
            entries.append(
                SelectionEntry(
                    kind="item",
                    section_index=section_index,
                    section_title=section.title,
                    item_index=local_index,
                    item_type=item.item_type,
                    item_content=item.content,
                    item_labels=list(item.labels) if item.labels else None,
                )
            )
    return entries


def _is_descendant_section(section: OutlineSection, ancestor: OutlineSection) -> bool:
    nodes = list(ancestor.children)
    while nodes:
        node = nodes.pop()
        if node is section:
            return True
        nodes.extend(node.children)
    return False
