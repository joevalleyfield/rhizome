"""Markdown bundle proposal heuristics."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

import yaml
from markdown_it import MarkdownIt
from markdown_it.token import Token

from rhizome.bundles import Bundle
from rhizome.projection.identity import anchor_uuid, tag_for_origin


@dataclass
class BundleProposal:
    bundle: Bundle
    nodes: List[Dict[str, object]]
    edges: List[Dict[str, object]]
    outline: str
    toc: str
    slug_map: Dict[str, str]


@dataclass
class Heading:
    level: int
    text: str
    body: str
    links: List[str]


def parse_markdown_bundle(path: Path) -> BundleProposal:
    """Parse a markdown file into a bundle proposal using markdown-it-py."""

    raw_text = path.read_text(encoding="utf-8")
    frontmatter, text = _split_frontmatter(raw_text)
    headings = _extract_headings(text)

    origin = "markdown"
    projection_tag = tag_for_origin(origin)

    nodes = []
    edges = []
    slug_map: Dict[str, str] = {}
    slug_to_uuid: Dict[str, str] = {}

    base_slug = _slug(path.stem)
    doc_anchor_uuid = anchor_uuid(origin, str(path), "document")
    doc_id = doc_anchor_uuid
    slug_to_uuid[base_slug] = doc_anchor_uuid
    nodes.append(
        {
            "id": doc_id,
            "type": "annotation",
            "name": f"{path.stem} document",
            "semantic": {"inputs": [], "outputs": [], "edges": []},
            "body": {"format": "markdown", "content": text},
            "meta": {
                "tags": ["document", projection_tag],
                "projection_hints": {
                    "source": origin,
                    "path": str(path),
                    "anchor": "document",
                    "slug": base_slug,
                    "uuid": doc_anchor_uuid,
                },
                "order": {"position": 0},
                **({"frontmatter": frontmatter} if frontmatter else {}),
            },
        }
    )

    seen_slugs: Dict[str, int] = {}

    def _dedupe_slug(base: str) -> str:
        count = seen_slugs.get(base, 0)
        seen_slugs[base] = count + 1
        return base if count == 0 else f"{base}-{count+1}"

    heading_infos: List[tuple[int, Heading, str, str]] = []

    # First pass: create nodes, build slug/uuid mappings
    for idx, heading in enumerate(headings):
        base_slug = _slug(heading.text)
        node_id = _dedupe_slug(base_slug)
        anchor_uuid_hint = anchor_uuid(origin, str(path), node_id)
        slug_to_uuid[node_id] = anchor_uuid_hint
        nodes.append(
            {
                "id": anchor_uuid_hint,
                "type": "annotation",
                "name": heading.text.strip(),
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": heading.body.strip() or heading.text.strip()},
                "meta": {
                    "tags": ["heading", f"h{heading.level}", projection_tag],
                    "projection_hints": {
                        "source": origin,
                        "path": str(path),
                        "anchor": node_id,
                        "slug": node_id,
                        "uuid": anchor_uuid_hint,
                    },
                    "order": {"position": idx + 1},
                    **({"links": heading.links} if heading.links else {}),
                },
            }
        )
        slug_map[heading.text.strip()] = node_id
        heading_infos.append((idx, heading, node_id, anchor_uuid_hint))

    # Second pass: build edges with full slug_to_uuid map available
    prev_id_at_level: Dict[int, str] = {}
    last_sibling_at_level: Dict[int, str] = {}

    for _idx, heading, node_id, anchor_uuid_hint in heading_infos:

        level = heading.level
        parent_level = level - 1
        parent_id = prev_id_at_level.get(parent_level, doc_id)
        edges.append(
            {
                "id": f"{node_id}-parent",
                "type": "annotation",
                "from": parent_id,
                "to": anchor_uuid_hint,
                "role": "section",
                "projection": {
                    "source": origin,
                    "path": str(path),
                    "anchor": heading.text.strip(),
                },
            }
        )

        if level in last_sibling_at_level:
            prev_sibling = last_sibling_at_level[level]
            edges.append(
                {
                    "id": f"{prev_sibling}-next-{node_id}",
                    "type": "annotation",
                    "from": prev_sibling,
                    "to": anchor_uuid_hint,
                    "role": "next",
                    "projection": {
                        "source": origin,
                        "path": str(path),
                        "anchor": heading.text.strip(),
                    },
                }
            )
        last_sibling_at_level[level] = anchor_uuid_hint
        prev_id_at_level[level] = anchor_uuid_hint

        # Link edges to in-doc anchors.
        for link in heading.links:
            if link.startswith("#"):
                target = _slug(link.lstrip("#"))
                target_uuid = slug_to_uuid.get(target, target)
                edges.append(
                    {
                        "id": f"{node_id}-link-{target}",
                        "type": "annotation",
                        "from": anchor_uuid_hint,
                        "to": target_uuid,
                        "role": "link",
                        "projection": {
                            "source": origin,
                            "path": str(path),
                            "anchor": heading.text.strip(),
                        },
                    }
                )
        # Semantic "uses" edges from body lines like "uses: target"
        for line in heading.body.splitlines():
            if line.lower().startswith("uses:"):
                tail = line.split(":", 1)[1]
                for raw_target in tail.replace(",", " ").split():
                    target_slug = _slug(raw_target)
                    target_uuid = slug_to_uuid.get(target_slug, target_slug)
                    edges.append(
                        {
                            "id": f"{node_id}-uses-{target_slug}",
                            "type": "semantic",
                            "from": anchor_uuid_hint,
                            "to": target_uuid,
                            "role": "uses",
                            "projection": {
                                "source": origin,
                                "path": str(path),
                                "anchor": heading.text.strip(),
                            },
                        }
                    )

    outline = _outline_from_headings(headings)
    toc = _toc_from_headings(headings)

    bundle = Bundle(
        id=f"bundle-{base_slug}",
        name=f"Bundle for {path.name}",
        nodes=[n["id"] for n in nodes],
        edges=[e["id"] for e in edges],
        events=[],
        metadata={"source": str(path), **({"frontmatter": frontmatter} if frontmatter else {})},
    )
    return BundleProposal(bundle=bundle, nodes=nodes, edges=edges, outline=outline, toc=toc, slug_map=slug_map)


def _split_frontmatter(text: str) -> tuple[Optional[Dict[str, object]], str]:
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            _, fm_text, rest = parts[0], parts[1], parts[2]
            try:
                return yaml.safe_load(fm_text) or {}, rest.lstrip()
            except yaml.YAMLError:
                return None, text
    return None, text


def _extract_headings(text: str) -> List[Heading]:
    parser = MarkdownIt()
    tokens = parser.parse(text)
    headings: List[Heading] = []

    indices = [i for i, t in enumerate(tokens) if t.type == "heading_open"]
    for idx, open_idx in enumerate(indices):
        level = int(tokens[open_idx].tag[1]) if tokens[open_idx].tag.startswith("h") else 1
        close_idx = open_idx + 1
        title = ""
        links: List[str] = []
        body_parts: List[str] = []

        # Next token is inline content of heading.
        if close_idx < len(tokens):
            inline = tokens[close_idx]
            title = inline.content.strip()
            links.extend(_extract_links(inline))

        # Body content: paragraphs between this heading close and next heading open.
        end = indices[idx + 1] if idx + 1 < len(indices) else len(tokens)
        body_chunk, body_links = _collect_paragraph_text(tokens[open_idx + 1 : end])
        body_parts.extend(body_chunk)
        links.extend(body_links)

        headings.append(Heading(level=level, text=title, body="\n".join(body_parts), links=list(dict.fromkeys(links))))

    return headings


def _collect_paragraph_text(tokens: List[Token]) -> tuple[List[str], List[str]]:
    parts: List[str] = []
    links: List[str] = []
    capture = False
    for token in tokens:
        if token.type == "paragraph_open":
            capture = True
            continue
        if token.type == "paragraph_close":
            capture = False
            continue
        if capture and token.type == "inline":
            parts.append(token.content.strip())
            links.extend(_extract_links(token))
    return parts, links


def _extract_links(inline_token: Token) -> List[str]:
    links: List[str] = []
    if inline_token.children:
        for child in inline_token.children:
            if child.type == "link_open":
                href = child.attrs.get("href") if child.attrs else None
                if href:
                    links.append(str(href))
    return links


def _slug(text: str) -> str:
    return "".join(ch.lower() if ch.isalnum() else "-" for ch in text).strip("-") or "section"


def _outline_from_headings(headings: List[Heading]) -> str:
    if not headings:
        return ""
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
