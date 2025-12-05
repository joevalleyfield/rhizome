"""Heuristics for parsing task templates for the projection registry."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Sequence, Tuple, Union


logger = logging.getLogger(__name__)

@dataclass
class TaskTemplate:
    """Structured representation of a Markdown task template."""

    id: str
    title: str
    path: Path
    metadata: Dict[str, Union[str, List[str]]]
    sections: Dict[str, str]
    status: str | None

    def to_dict(self) -> Dict[str, Union[str, List[str], Dict[str, str]]]:
        return {
            "id": self.id,
            "title": self.title,
            "path": str(self.path),
            "metadata": self.metadata,
            "sections": self.sections,
            "status": self.status,
        }


def parse_task_template(path: Path, *, repo_root: Path | None = None) -> TaskTemplate:
    """Parse a single Markdown task template into its structured fields."""

    repo_root = (repo_root or Path(".")).resolve()
    lines = path.read_text(encoding="utf-8").splitlines()

    title_idx, title = _find_title(lines)
    metadata, consumed = _parse_metadata(lines[title_idx + 1 :])
    section_lines = lines[title_idx + 1 + consumed :]
    sections = _parse_sections(section_lines)
    status = sections.get("Status")

    try:
        relative_id = path.relative_to(repo_root)
    except ValueError:
        id_value = str(path)
    else:
        id_value = relative_id.as_posix()

    return TaskTemplate(
        id=id_value,
        title=title,
        path=path,
        metadata=metadata,
        sections=sections,
        status=status,
    )


def discover_task_templates(
    root: Path | None = None, *, repo_root: Path | None = None
) -> List[TaskTemplate]:
    """Discover all task templates under `docs/tasks` and parse them."""

    root_path = (root or Path("docs/tasks")).resolve()
    repo_root = (repo_root or Path(".")).resolve()
    templates: List[TaskTemplate] = []

    for candidate in sorted(root_path.rglob("*.md")):
        if not candidate.is_file():
            continue
        try:
            templates.append(parse_task_template(candidate, repo_root=repo_root))
        except ValueError as exc:
            logger.debug("skipping %s: %s", candidate, exc)

    return templates


def _find_title(lines: Sequence[str]) -> Tuple[int, str]:
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("# "):
            return idx, stripped[2:].strip()
    raise ValueError("task template missing `#` title")


def _parse_metadata(lines: Sequence[str]) -> Tuple[Dict[str, Union[str, List[str]]], int]:
    metadata: Dict[str, Union[str, List[str]]] = {}
    idx = 0

    while idx < len(lines):
        line = lines[idx]
        stripped = line.strip()
        if not stripped:
            idx += 1
            continue
        if stripped.startswith("## "):
            break
        if not stripped.startswith("- "):
            break

        indent = len(line) - len(line.lstrip())
        entry = stripped[2:].strip()

        if ":" in entry:
            key, value = entry.split(":", 1)
            key = key.strip()
            value = value.strip()
        else:
            key = entry
            value = ""

        idx += 1
        nested, idx = _collect_nested(lines, idx, indent)

        if nested:
            metadata[key] = nested
        elif value:
            metadata[key] = value
        else:
            metadata[key] = ""

    return metadata, idx


def _collect_nested(
    lines: Sequence[str], start: int, base_indent: int
) -> Tuple[List[str], int]:
    items: List[str] = []
    idx = start

    while idx < len(lines):
        line = lines[idx]
        stripped = line.strip()
        if not stripped:
            idx += 1
            continue

        indent = len(line) - len(line.lstrip())
        if indent <= base_indent or not stripped.startswith("- "):
            break

        items.append(stripped[2:].strip())
        idx += 1

    return items, idx


def _parse_sections(lines: Sequence[str]) -> Dict[str, str]:
    sections: Dict[str, str] = {}
    current: str | None = None
    buffer: List[str] = []
    started = False

    for raw in lines:
        stripped = raw.strip()
        if stripped.startswith("## "):
            if current:
                cleaned = _clean_section(buffer)
                if cleaned:
                    sections[current] = cleaned
            current = stripped[3:].strip()
            buffer = []
            started = True
            continue

        if not started:
            continue

        buffer.append(raw)

    if current:
        cleaned = _clean_section(buffer)
        if cleaned:
            sections[current] = cleaned

    return sections


def _clean_section(lines: Sequence[str]) -> str:
    text = "\n".join(lines).strip()
    return text
