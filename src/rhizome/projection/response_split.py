"""Response decomposition projection helpers."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Iterable, List, Tuple


_LIST_PATTERN = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+")
_BLOCKQUOTE_PATTERN = re.compile(r"^\s*>\s?")


@dataclass(frozen=True)
class ResponsePart:
    part_type: str
    content: str
    source_response_id: str

    def to_dict(self) -> dict[str, str]:
        return {
            "type": "ResponsePart",
            "part_type": self.part_type,
            "content": self.content,
            "source_response_id": self.source_response_id,
        }


def _is_list_block(lines: Iterable[str]) -> bool:
    saw_content = False
    for line in lines:
        if not line.strip():
            continue
        saw_content = True
        if not _LIST_PATTERN.match(line):
            return False
    return saw_content


def _is_blockquote_block(lines: Iterable[str]) -> bool:
    saw_content = False
    for line in lines:
        if not line.strip():
            continue
        saw_content = True
        if not _BLOCKQUOTE_PATTERN.match(line):
            return False
    return saw_content


def _split_blocks(text: str) -> List[Tuple[str, str]]:
    lines = text.splitlines(keepends=True)
    blocks: List[Tuple[str, str]] = []
    idx = 0

    while idx < len(lines):
        line = lines[idx]
        if line.strip().startswith("```"):
            start = idx
            idx += 1
            while idx < len(lines) and not lines[idx].strip().startswith("```"):
                idx += 1
            if idx < len(lines):
                idx += 1
            content = "".join(lines[start:idx])
            if content:
                blocks.append(("code", content))
            continue

        if not line.strip():
            idx += 1
            continue

        start = idx
        while idx < len(lines):
            if not lines[idx].strip() or lines[idx].strip().startswith("```"):
                break
            idx += 1
        content = "".join(lines[start:idx])
        if content.strip():
            if _is_list_block(lines[start:idx]):
                part_type = "list"
            elif _is_blockquote_block(lines[start:idx]):
                part_type = "blockquote"
            else:
                part_type = "prose"
            blocks.append((part_type, content))

    return blocks


def build_response_parts(response_id: str, text: str) -> List[ResponsePart]:
    return [
        ResponsePart(part_type=part_type, content=content, source_response_id=response_id)
        for part_type, content in _split_blocks(text)
    ]
