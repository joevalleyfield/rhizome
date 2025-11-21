"""Markdown bundle proposal heuristics."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

from markdown_it import MarkdownIt

from rhizome.bundles import Bundle


@dataclass
class BundleProposal:
    bundle: Bundle
    outline: str
    toc: str


@dataclass
class Heading:
    level: int
    text: str


def parse_markdown_bundle(path: Path) -> BundleProposal:
    """Parse a markdown file into a bundle proposal.

    Heuristic:
    - Each heading becomes an annotation node.
    - A root document node anchors the file.
    - Edges:
      - doc -> section (annotation)
      - section -> subsection (annotation)
      - sequence edges between sibling sections (annotation/layout)
    """

    text = path.read_text(encoding="utf-8")
    headings = _extract_headings(text)

    nodes = []
    edges = []

    doc_id = _slug(path.stem)
    nodes.append(
        {
            "id": doc_id,
            "type": "annotation",
            "name": path.stem,
            "semantic": {"inputs": [], "outputs": [], "edges": []},
            "body": {"format": "markdown", "content": text},
            "meta": {"tags": ["document"]},
        }
    )

    prev_id_at_level = {}
    last_sibling_at_level = {}

    for heading in headings:
        node_id = _slug(heading.text)
        nodes.append(
            {
                "id": node_id,
                "type": "annotation",
                "name": heading.text.strip(),
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": heading.text.strip()},
                "meta": {"tags": ["heading", f"h{heading.level}"]},
            }
        )

        level = heading.level
        parent_level = level - 1
        parent_id = prev_id_at_level.get(parent_level, doc_id)
        edges.append(
            {
                "id": f"{node_id}-parent",
                "type": "annotation",
                "from": parent_id,
                "to": node_id,
                "role": "section",
            }
        )

        if level in last_sibling_at_level:
            prev_sibling = last_sibling_at_level[level]
            edges.append(
                {
                    "id": f"{prev_sibling}-next-{node_id}",
                    "type": "annotation",
                    "from": prev_sibling,
                    "to": node_id,
                    "role": "next",
                }
            )
        last_sibling_at_level[level] = node_id
        prev_id_at_level[level] = node_id

    outline = _outline_from_headings(headings)
    toc = _toc_from_headings(headings)

    bundle = Bundle(
        id=f"bundle-{doc_id}",
        name=f"Bundle for {path.name}",
        nodes=[n["id"] for n in nodes],
        edges=[e["id"] for e in edges],
        events=[],
        metadata={"source": str(path)},
    )
    return BundleProposal(bundle=bundle, outline=outline, toc=toc)


def _extract_headings(text: str) -> List[Heading]:
    parser = MarkdownIt()
    tokens = parser.parse(text)
    headings: List[Heading] = []
    for idx, token in enumerate(tokens):
        if token.type != "heading_open":
            continue
        level = int(token.tag[1]) if token.tag.startswith("h") else 1
        # Next sibling token with content holds the text.
        if idx + 1 < len(tokens):
            content_token = tokens[idx + 1]
            title = content_token.content.strip()
            if title:
                headings.append(Heading(level=level, text=title))
    return headings


def _slug(text: str) -> str:
    return "".join(ch.lower() if ch.isalnum() else "-" for ch in text).strip("-") or "section"


def _outline_from_headings(headings: List[Heading]) -> str:
    lines = []
    for h in headings:
        prefix = "  " * (h.level - 1) + "- "
        lines.append(f"{prefix}{h.text.strip()}")
    return "\n".join(lines)


def _toc_from_headings(headings: List[Heading]) -> str:
    lines = ["Table of Contents:"]
    for h in headings:
        indent = "  " * (h.level - 1)
        lines.append(f"{indent}- {h.text.strip()}")
    return "\n".join(lines)
