"""Human-oriented outline projection for response parts."""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Iterable, List, Optional, Tuple

from rhizome.projection.response_split import build_response_parts


_HEADER_PATTERN = re.compile(r"^\s{0,3}(?P<hashes>#{1,6})\s+(?P<title>.+?)\s*$")
_LIST_PATTERN = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+")


@dataclass
class OutlineItem:
    item_type: str
    content: str
    labels: List[str] = field(default_factory=list)


@dataclass
class OutlineSection:
    title: str
    level: int
    items: List[OutlineItem] = field(default_factory=list)
    children: List["OutlineSection"] = field(default_factory=list)


@dataclass
class OutlineFrameItem:
    item_type: str
    content: str


@dataclass
class OutlineFrameSection:
    title: str
    level: int
    items: List[OutlineFrameItem] = field(default_factory=list)
    children: List["OutlineFrameSection"] = field(default_factory=list)


def _first_non_empty_line(lines: Iterable[str]) -> Optional[str]:
    for line in lines:
        stripped = line.strip()
        if stripped:
            return stripped
    return None


def _summarize_prose(text: str) -> Optional[str]:
    return _first_non_empty_line(text.splitlines())


def _summarize_list(text: str) -> Optional[str]:
    line = _first_non_empty_line(text.splitlines())
    if not line:
        return None
    return _LIST_PATTERN.sub("", line).strip() or None


def _summarize_code(text: str) -> Tuple[Optional[str], bool]:
    lines = text.splitlines()
    lang = None
    if lines and lines[0].lstrip().startswith("```"):
        lang = lines[0].lstrip()[3:].strip() or None
    code_lines = []
    for line in lines[1:]:
        if line.lstrip().startswith("```"):
            break
        code_lines.append(line)
    summary = _first_non_empty_line(code_lines)
    is_example = any(line.lstrip().startswith(("$", ">>>")) for line in code_lines)
    if summary:
        if lang:
            return f"{lang}: {summary}", is_example
        return summary, is_example
    if lang:
        return lang, is_example
    return "code block", is_example


def _split_heading(text: str) -> Tuple[Optional[int], Optional[str], str]:
    lines = text.splitlines()
    for idx, line in enumerate(lines):
        match = _HEADER_PATTERN.match(line)
        if match:
            title = match.group("title").strip()
            level = len(match.group("hashes"))
            remainder = "\n".join(lines[idx + 1 :]).strip("\n")
            return level, title or None, remainder
        if line.strip():
            break
    return None, None, text


def _append_item(
    section: OutlineSection, item_type: str, content: Optional[str], *, labels: Optional[List[str]] = None
) -> None:
    if not content:
        return
    labels = labels or []
    if item_type == "prose" and section.items and section.items[-1].item_type == "prose":
        section.items[-1].content = f"{section.items[-1].content} {content}".strip()
        section.items[-1].labels.extend(label for label in labels if label not in section.items[-1].labels)
        return
    section.items.append(OutlineItem(item_type=item_type, content=content, labels=labels))


def _append_part_to_section(section: OutlineSection, part_type: str, content: str) -> None:
    if part_type == "list":
        _append_item(section, "list", _summarize_list(content))
        return
    if part_type == "code":
        summary, is_example = _summarize_code(content)
        labels = ["example"] if is_example else None
        _append_item(section, "code", summary, labels=labels)
        return
    _append_item(section, "prose", _summarize_prose(content))


def _append_frame_item(section: OutlineFrameSection, part_type: str, content: str) -> None:
    if not content:
        return
    if part_type == "prose" and section.items and section.items[-1].item_type == "prose":
        section.items[-1].content = f"{section.items[-1].content}\n\n{content}".strip()
        return
    section.items.append(OutlineFrameItem(item_type=part_type, content=content))


def build_response_outline(response_id: str, text: str) -> List[OutlineSection]:
    root = OutlineSection(title="", level=0)
    stack: List[OutlineSection] = [root]

    for part in build_response_parts(response_id, text):
        if part.part_type == "prose":
            level, title, remainder = _split_heading(part.content)
            if title and level is not None:
                while stack and stack[-1].level >= level:
                    stack.pop()
                parent = stack[-1] if stack else root
                current = OutlineSection(title=title, level=level)
                parent.children.append(current)
                stack.append(current)
                if remainder.strip():
                    for remainder_part in build_response_parts(response_id, remainder):
                        _append_part_to_section(current, remainder_part.part_type, remainder_part.content)
                continue
            current = stack[-1]
            if current is root:
                overview = OutlineSection(title="Overview", level=1)
                root.children.append(overview)
                stack.append(overview)
                current = overview
            _append_part_to_section(current, part.part_type, part.content)
            continue

        current = stack[-1]
        if current is root:
            overview = OutlineSection(title="Overview", level=1)
            root.children.append(overview)
            stack.append(overview)
            current = overview
        _append_part_to_section(current, part.part_type, part.content)

    return [section for section in root.children if section.title or section.items or section.children]


def build_response_outline_frames(response_id: str, text: str) -> List[OutlineFrameSection]:
    root = OutlineFrameSection(title="", level=0)
    stack: List[OutlineFrameSection] = [root]

    for part in build_response_parts(response_id, text):
        if part.part_type == "prose":
            level, title, remainder = _split_heading(part.content)
            if title and level is not None:
                while stack and stack[-1].level >= level:
                    stack.pop()
                parent = stack[-1] if stack else root
                current = OutlineFrameSection(title=title, level=level)
                parent.children.append(current)
                stack.append(current)
                if remainder.strip():
                    for remainder_part in build_response_parts(response_id, remainder):
                        _append_frame_item(current, remainder_part.part_type, remainder_part.content)
                continue
            current = stack[-1]
            if current is root:
                overview = OutlineFrameSection(title="Overview", level=1)
                root.children.append(overview)
                stack.append(overview)
                current = overview
            _append_frame_item(current, part.part_type, part.content)
            continue

        current = stack[-1]
        if current is root:
            overview = OutlineFrameSection(title="Overview", level=1)
            root.children.append(overview)
            stack.append(overview)
            current = overview
        _append_frame_item(current, part.part_type, part.content)

    return [section for section in root.children if section.title or section.items or section.children]


def iter_outline_sections(sections: Iterable[OutlineSection]) -> List[Tuple[int, OutlineSection]]:
    ordered: List[Tuple[int, OutlineSection]] = []
    index = 1

    def _walk(nodes: Iterable[OutlineSection]) -> None:
        nonlocal index
        for node in nodes:
            ordered.append((index, node))
            index += 1
            if node.children:
                _walk(node.children)

    _walk(sections)
    return ordered


def iter_outline_items(
    sections: Iterable[OutlineSection],
) -> List[Tuple[int, int, int, OutlineSection, OutlineItem]]:
    ordered_sections = iter_outline_sections(sections)
    items: List[Tuple[int, int, int, OutlineSection, OutlineItem]] = []
    global_index = 1

    for section_index, section in ordered_sections:
        for local_index, item in enumerate(section.items, start=1):
            items.append((global_index, section_index, local_index, section, item))
            global_index += 1

    return items
