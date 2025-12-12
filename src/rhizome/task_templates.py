"""Heuristics for parsing task templates for the projection registry."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, Iterator, List, Sequence, Tuple, Union

import yaml

from rhizome.task_identity import stable_template_uuid, validate_template_uuid
logger = logging.getLogger(__name__)


def _slugify(text: str) -> str:
    slug = "".join(ch if ch.isalnum() or ch == "-" else "-" for ch in text.strip().lower())
    return "-".join(part for part in slug.split("-") if part)


def _ensure_list(value: Union[str, List[str], None]) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [item for item in value if item]
    stripped = value.strip()
    return [stripped] if stripped else []


def _extract_declared_uuid(metadata: Dict[str, Union[str, List[str]]]) -> str | None:
    """Optional UUID declaration in template metadata (case-insensitive)."""

    for key, raw_value in metadata.items():
        if key.lower().replace("_", "-") not in {"uuid", "stable-uuid", "stable uuid"}:
            continue
        if isinstance(raw_value, str):
            candidate = raw_value.strip()
            if candidate:
                return candidate
    return None


@dataclass
class TemplateSection:
    """Normalized representation of a section inside a task template."""

    name: str
    canonical_name: str
    content: str
    required: bool
    order: int

    def to_dict(self) -> Dict[str, Union[str, bool, int]]:
        return {
            "name": self.name,
            "canonical_name": self.canonical_name,
            "content": self.content,
            "required": self.required,
            "order": self.order,
        }


@dataclass
class TaskTemplate:
    """Structured representation of a Markdown task template."""

    id: str
    title: str
    path: Path
    metadata: Dict[str, Union[str, List[str]]]
    sections: List[TemplateSection]
    status: str | None

    def to_dict(self) -> Dict[str, Union[str, List[TemplateSection], Dict[str, Union[str, List[str]]]]]:
        return {
            "id": self.id,
            "title": self.title,
            "path": str(self.path),
            "metadata": self.metadata,
            "sections": [section.to_dict() for section in self.sections],
            "status": self.status,
        }

    def to_summary(self, *, generated_at: str, projection_origin: str) -> Dict[str, Any]:
        declared_uuid = _extract_declared_uuid(self.metadata)
        stable_id = validate_template_uuid(self.id, declared_uuid)
        identity = {
            "file_id": self.id,
            "human_title": self.title,
            "stable_uuid": stable_id,
        }
        capabilities: List[Dict[str, Any]] = []
        seen: set[str] = set()
        for raw_name in sorted(_ensure_list(self.metadata.get("Enables"))):
            if not raw_name:
                continue
            slug = _slugify(raw_name or "capability")
            if not slug:
                slug = "capability"
            if slug in seen:
                continue
            seen.add(slug)
            capabilities.append(
                {
                    "id": f"cap:{slug}",
                    "name": raw_name,
                    "description": None,
                    "introduced_by": {"identity": dict(identity)},
                }
            )
        dependencies: List[Dict[str, Any]] = []
        for target in sorted(_ensure_list(self.metadata.get("Depends on"))):
            if not target:
                continue
            dependencies.append(
                {
                    "type": "depends_on",
                    "target": {
                        "identity": {
                            "file_id": target,
                            "human_title": None,
                            "stable_uuid": stable_template_uuid(target),
                        }
                    },
                    "description": None,
                }
            )
        for capability in capabilities:
            dependencies.append(
                {
                    "type": "enables",
                    "target": {
                        "identity": {
                            "file_id": capability["id"],
                            "human_title": capability["name"],
                            "stable_uuid": stable_template_uuid(capability["id"]),
                        }
                    },
                    "description": None,
                }
            )
        progress_count = sum(
            1
            for section in self.sections
            if section.canonical_name == "progress" and section.content.strip()
        )
        lifecycle = {"state": self.status, "progress_count": progress_count}
        anchors = [{"origin": "markdown", "path": self.id, "section": None}]
        projection = {"origin": projection_origin, "path": self.id}
        summary_meta = {"schema_version": "task_template:v0", "generated_at": generated_at}
        return {
            "identity": identity,
            "capabilities": capabilities,
            "dependencies": dependencies,
            "lifecycle": lifecycle,
            "anchors": anchors,
            "projection": projection,
            "meta": summary_meta,
        }
def _resolve_schema_dir() -> Path:
    current = Path(__file__).resolve()
    for parent in current.parents:
        schema_dir = parent / "schema"
        if schema_dir.is_dir():
            return schema_dir
    raise FileNotFoundError("schema directory not found relative to task_templates module")


def _load_task_shape_grammar() -> Dict[str, Union[List[str], Dict[str, str], Dict[str, Union[bool, Dict[str, str]]]]]:
    schema_dir = _resolve_schema_dir()
    grammar_path = schema_dir / "task_shape.yaml"
    if not grammar_path.exists():
        raise FileNotFoundError(f"{grammar_path} not found")
    with grammar_path.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return data or {}


_TASK_SHAPE_GRAMMAR = _load_task_shape_grammar()
_CANONICAL_NAMES = dict(_TASK_SHAPE_GRAMMAR.get("canonical_names", {}))
_REQUIRED_SECTIONS = tuple(
    _CANONICAL_NAMES.get(entry, _slugify(entry)) for entry in _TASK_SHAPE_GRAMMAR.get("required_sections", [])
)
_OPTIONAL_SECTIONS = tuple(
    _CANONICAL_NAMES.get(entry, _slugify(entry)) for entry in _TASK_SHAPE_GRAMMAR.get("optional_sections", [])
)
_CANONICAL_DISPLAY = {v: k for k, v in _CANONICAL_NAMES.items()}
_CANONICAL_BY_DISPLAY = {display.lower(): canonical for display, canonical in _CANONICAL_NAMES.items()}
_CANONICAL_BY_VALUE = {canonical.lower(): canonical for canonical in _CANONICAL_NAMES.values()}
_DETERMINISTIC_ORDER = tuple(
    _CANONICAL_NAMES.get(entry, _slugify(entry)) for entry in _TASK_SHAPE_GRAMMAR.get("deterministic_order", [])
)
_ORDER_INDEX = {canonical: idx for idx, canonical in enumerate(_DETERMINISTIC_ORDER)}
_NORMALIZATION_HINTS = {}
for chunk in _TASK_SHAPE_GRAMMAR.get("normalization_hints", []):
    if isinstance(chunk, dict):
        _NORMALIZATION_HINTS.update(chunk)
_HEADING_ALIASES = {
    alias.lower(): canonical
    for alias, canonical_display in (_NORMALIZATION_HINTS.get("heading_aliases") or {}).items()
    if (canonical := _CANONICAL_NAMES.get(canonical_display))
}
_TRIM_WHITESPACE = bool(_NORMALIZATION_HINTS.get("trim_whitespace"))
_COLLAPSE_BLANK_LINES = bool(_NORMALIZATION_HINTS.get("collapse_blank_lines"))


def _canonical_section_name(raw_name: str) -> str:
    normalized = raw_name.strip()
    key = normalized.lower()
    if key in _HEADING_ALIASES:
        return _HEADING_ALIASES[key]
    if key in _CANONICAL_BY_DISPLAY:
        return _CANONICAL_BY_DISPLAY[key]
    if key in _CANONICAL_BY_VALUE:
        return _CANONICAL_BY_VALUE[key]
    return _slugify(normalized)


def _normalize_section_content(lines: Sequence[str]) -> str:
    text_lines = [line.rstrip() for line in lines]
    if _TRIM_WHITESPACE:
        text_lines = [line.strip() for line in text_lines]
    content = "\n".join(text_lines).strip()
    if _COLLAPSE_BLANK_LINES:
        collapsed: List[str] = []
        previous_blank = False
        for line in content.splitlines():
            if not line.strip():
                if previous_blank:
                    continue
                previous_blank = True
                collapsed.append("")
                continue
            previous_blank = False
            collapsed.append(line)
        content = "\n".join(collapsed).strip()
    return content


def _collect_section_blocks(lines: Sequence[str]) -> List[Tuple[str, List[str]]]:
    sections: List[Tuple[str, List[str]]] = []
    current_name: str | None = None
    buffer: List[str] = []
    started = False

    for raw in lines:
        stripped = raw.strip()
        if stripped.startswith("## "):
            if current_name:
                sections.append((current_name, buffer))
            current_name = stripped[3:].strip()
            buffer = []
            started = True
            continue
        if not started:
            continue
        buffer.append(raw)

    if current_name:
        sections.append((current_name, buffer))

    return sections


def _build_sections(lines: Sequence[str]) -> List[TemplateSection]:
    raw_sections = _collect_section_blocks(lines)
    canonical_sections: Dict[str, TemplateSection] = {}
    other_sections: List[TemplateSection] = []
    extra_order = len(_DETERMINISTIC_ORDER)

    for raw_name, block in raw_sections:
        canonical = _canonical_section_name(raw_name)
        content = _normalize_section_content(block)
        required = canonical in _REQUIRED_SECTIONS
        if canonical in _ORDER_INDEX and canonical not in canonical_sections:
            section = TemplateSection(
                name=raw_name,
                canonical_name=canonical,
                content=content,
                required=required,
                order=_ORDER_INDEX[canonical],
            )
            canonical_sections[canonical] = section
        else:
            sections_entry = TemplateSection(
                name=raw_name,
                canonical_name=canonical,
                content=content,
                required=required,
                order=extra_order,
            )
            other_sections.append(sections_entry)
            extra_order += 1

    ordered_sections: List[TemplateSection] = []
    for canonical in _DETERMINISTIC_ORDER:
        section = canonical_sections.get(canonical)
        if section:
            ordered_sections.append(section)
        elif canonical in _REQUIRED_SECTIONS:
            display_name = _CANONICAL_DISPLAY.get(canonical, canonical.replace("-", " ").title())
            ordered_sections.append(
                TemplateSection(
                    name=display_name,
                    canonical_name=canonical,
                    content="",
                    required=True,
                    order=_ORDER_INDEX[canonical],
                )
            )

    ordered_sections.extend(sorted(other_sections, key=lambda sec: sec.order))
    return ordered_sections


def _build_sections_from_payload(sections: Dict[str, Any]) -> List[TemplateSection]:
    canonical_sections: Dict[str, TemplateSection] = {}
    other_sections: List[TemplateSection] = []
    extra_order = len(_DETERMINISTIC_ORDER)

    for raw_name, content_value in sections.items():
        raw_text = "" if content_value is None else str(content_value)
        content = _normalize_section_content(raw_text.splitlines())
        canonical = _canonical_section_name(raw_name)
        required = canonical in _REQUIRED_SECTIONS
        if canonical in _ORDER_INDEX and canonical not in canonical_sections:
            section = TemplateSection(
                name=raw_name,
                canonical_name=canonical,
                content=content,
                required=required,
                order=_ORDER_INDEX[canonical],
            )
            canonical_sections[canonical] = section
        else:
            other_sections.append(
                TemplateSection(
                    name=raw_name,
                    canonical_name=canonical,
                    content=content,
                    required=required,
                    order=extra_order,
                )
            )
            extra_order += 1

    ordered_sections: List[TemplateSection] = []
    for canonical in _DETERMINISTIC_ORDER:
        section = canonical_sections.get(canonical)
        if section:
            ordered_sections.append(section)
        elif canonical in _REQUIRED_SECTIONS:
            display_name = _CANONICAL_DISPLAY.get(canonical, canonical.replace("-", " ").title())
            ordered_sections.append(
                TemplateSection(
                    name=display_name,
                    canonical_name=canonical,
                    content="",
                    required=True,
                    order=_ORDER_INDEX[canonical],
                )
            )

    ordered_sections.extend(sorted(other_sections, key=lambda sec: sec.order))
    return ordered_sections


def _extract_status(sections: Iterable[TemplateSection]) -> str | None:
    for section in sections:
        if section.name.strip().lower() == "status":
            return section.content or None
    return None


def parse_task_template(path: Path, *, repo_root: Path | None = None) -> TaskTemplate:
    """Parse a single Markdown task template into its structured fields."""

    repo_root = (repo_root or Path(".")).resolve()
    lines = path.read_text(encoding="utf-8").splitlines()

    title_idx, title = _find_title(lines)
    metadata, consumed = _parse_metadata(lines[title_idx + 1 :])
    section_lines = lines[title_idx + 1 + consumed :]
    sections = _build_sections(section_lines)
    status = _extract_status(sections)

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


def parse_task_template_payload(payload: Dict[str, Any], *, repo_root: Path | None = None) -> TaskTemplate:
    """Parse a structured payload into a TaskTemplate using Task Shape normalization."""

    if "title" not in payload:
        raise ValueError("task template payload missing `title`")

    repo_root = (repo_root or Path(".")).resolve()
    raw_id = str(payload.get("id") or payload.get("path") or "")
    if not raw_id:
        raise ValueError("task template payload missing `id` or `path`")
    path = (repo_root / raw_id).resolve()
    try:
        relative_id = path.relative_to(repo_root)
        id_value = relative_id.as_posix()
    except ValueError:
        id_value = raw_id

    sections_payload = payload.get("sections") or {}
    sections = _build_sections_from_payload(sections_payload)
    status = payload.get("status") or _extract_status(sections)
    metadata = payload.get("metadata") or {}

    return TaskTemplate(
        id=id_value,
        title=str(payload["title"]),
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
