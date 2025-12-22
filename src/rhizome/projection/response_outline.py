"""Human-oriented outline projection for response parts."""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Iterable, List, Optional, Tuple

from rhizome.projection.response_split import build_response_parts


_HEADER_PATTERN = re.compile(r"^\s{0,3}(?P<hashes>#{1,6})\s+(?P<title>.+?)\s*$")
_LIST_PATTERN = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+")
_BLOCKQUOTE_PATTERN = re.compile(r"^\s*>\s?")


@dataclass
class OutlineNode:
    kind: str
    payload: Optional[str] = None
    children: List["OutlineNode"] = field(default_factory=list)
    level: Optional[int] = None

    def __post_init__(self) -> None:
        if self.payload and self.children:
            raise ValueError("outline node cannot have both payload and children")


@dataclass
class OutlineFrameNode:
    kind: str
    payload: Optional[str] = None
    children: List["OutlineFrameNode"] = field(default_factory=list)
    level: Optional[int] = None

    def __post_init__(self) -> None:
        if self.payload and self.children:
            raise ValueError("outline frame node cannot have both payload and children")


def _first_non_empty_line(lines: Iterable[str]) -> Optional[str]:
    for line in lines:
        stripped = line.strip()
        if stripped:
            return stripped
    return None


def _summarize_prose(text: str) -> Optional[str]:
    return _first_non_empty_line(text.splitlines())


def _summarize_list_item(text: str) -> Optional[str]:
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


def _strip_blockquote_markers(text: str) -> str:
    return "\n".join(_BLOCKQUOTE_PATTERN.sub("", line) for line in text.splitlines())


def _list_items_from_block(text: str) -> List[str]:
    items: List[str] = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if not _LIST_PATTERN.match(line):
            if items:
                items[-1] = f"{items[-1]}\n{line.strip()}".strip()
            continue
        items.append(_LIST_PATTERN.sub("", line).rstrip())
    return items


def _node_from_part(part_type: str, content: str, *, summarize: bool) -> Optional[OutlineNode]:
    if not content.strip():
        return None
    if part_type == "list":
        items = _list_items_from_block(content)
        children = []
        for item in items:
            payload = _summarize_list_item(item) if summarize else item
            if payload:
                children.append(OutlineNode(kind="list_item", payload=payload))
        if not children:
            return None
        return OutlineNode(kind="list", children=children)
    if part_type == "code":
        if summarize:
            summary, _ = _summarize_code(content)
            if not summary:
                return None
            return OutlineNode(kind="codeblock", payload=summary)
        return OutlineNode(kind="codeblock", payload=content.rstrip())
    if part_type == "blockquote":
        payload = _summarize_prose(_strip_blockquote_markers(content)) if summarize else _strip_blockquote_markers(content)
        if not payload:
            return None
        return OutlineNode(kind="blockquote", payload=payload)
    payload = _summarize_prose(content) if summarize else content.rstrip()
    if not payload:
        return None
    return OutlineNode(kind="paragraph", payload=payload)


def _frame_node_from_part(part_type: str, content: str) -> Optional[OutlineFrameNode]:
    if not content.strip():
        return None
    if part_type == "list":
        items = _list_items_from_block(content)
        children = []
        for item in items:
            payload = item
            if payload:
                children.append(OutlineFrameNode(kind="list_item", payload=payload))
        if not children:
            return None
        return OutlineFrameNode(kind="list", children=children)
    if part_type == "code":
        return OutlineFrameNode(kind="codeblock", payload=content.rstrip())
    if part_type == "blockquote":
        return OutlineFrameNode(kind="blockquote", payload=_strip_blockquote_markers(content))
    return OutlineFrameNode(kind="paragraph", payload=content.rstrip())


def _append_part_to_section(section: OutlineNode, part_type: str, content: str, *, summarize: bool) -> None:
    node = _node_from_part(part_type, content, summarize=summarize)
    if node is None:
        return
    section.children.append(node)


def _append_frame_part_to_section(section: OutlineFrameNode, part_type: str, content: str) -> None:
    node = _frame_node_from_part(part_type, content)
    if node is None:
        return
    section.children.append(node)


def build_response_outline(response_id: str, text: str) -> OutlineNode:
    root = OutlineNode(kind="section", level=0)
    stack: List[OutlineNode] = [root]

    for part in build_response_parts(response_id, text):
        if part.part_type == "prose":
            level, title, remainder = _split_heading(part.content)
            if title and level is not None:
                while stack and (stack[-1].level or 0) >= level:
                    stack.pop()
                parent = stack[-1] if stack else root
                current = OutlineNode(kind="section", level=level)
                current.children.append(OutlineNode(kind="heading", payload=title))
                parent.children.append(current)
                stack.append(current)
                if remainder.strip():
                    for remainder_part in build_response_parts(response_id, remainder):
                        _append_part_to_section(
                            current,
                            remainder_part.part_type,
                            remainder_part.content,
                            summarize=True,
                        )
                continue
            current = stack[-1]
            _append_part_to_section(current, part.part_type, part.content, summarize=True)
            continue

        current = stack[-1]
        _append_part_to_section(current, part.part_type, part.content, summarize=True)

    return root


def build_response_outline_frames(response_id: str, text: str) -> OutlineFrameNode:
    root = OutlineFrameNode(kind="section", level=0)
    stack: List[OutlineFrameNode] = [root]

    for part in build_response_parts(response_id, text):
        if part.part_type == "prose":
            level, title, remainder = _split_heading(part.content)
            if title and level is not None:
                while stack and (stack[-1].level or 0) >= level:
                    stack.pop()
                parent = stack[-1] if stack else root
                current = OutlineFrameNode(kind="section", level=level)
                current.children.append(OutlineFrameNode(kind="heading", payload=title))
                parent.children.append(current)
                stack.append(current)
                if remainder.strip():
                    for remainder_part in build_response_parts(response_id, remainder):
                        _append_frame_part_to_section(current, remainder_part.part_type, remainder_part.content)
                continue
            current = stack[-1]
            _append_frame_part_to_section(current, part.part_type, part.content)
            continue

        current = stack[-1]
        _append_frame_part_to_section(current, part.part_type, part.content)

    return root


def iter_outline_nodes(root: OutlineNode) -> List[Tuple[List[int], OutlineNode]]:
    ordered: List[Tuple[List[int], OutlineNode]] = []

    def _walk(node: OutlineNode, path: List[int]) -> None:
        ordered.append((path, node))
        if node.payload is not None:
            return
        for idx, child in enumerate(node.children, start=1):
            _walk(child, path + [idx])

    _walk(root, [])
    return ordered


def iter_outline_frame_nodes(root: OutlineFrameNode) -> List[Tuple[List[int], OutlineFrameNode]]:
    ordered: List[Tuple[List[int], OutlineFrameNode]] = []

    def _walk(node: OutlineFrameNode, path: List[int]) -> None:
        ordered.append((path, node))
        if node.payload is not None:
            return
        for idx, child in enumerate(node.children, start=1):
            _walk(child, path + [idx])

    _walk(root, [])
    return ordered
