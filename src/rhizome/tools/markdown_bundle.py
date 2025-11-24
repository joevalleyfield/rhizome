"""CLI to generate bundle proposals from Markdown files."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml
from rhizome.markdown import parse_markdown_bundle


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert Markdown to bundle proposal")
    parser.add_argument("--md", required=True, type=Path, help="Path to markdown file")
    parser.add_argument("--out", required=True, type=Path, help="Path to write bundle YAML/JSON")
    parser.add_argument(
        "--bundle-out",
        type=Path,
        help="Optional path to write the bundle header (YAML) for downstream export",
    )

    args = parser.parse_args(argv)

    proposal = parse_markdown_bundle(args.md)

    payload = {
        "bundle": {
            "id": proposal.bundle.id,
            "name": proposal.bundle.name,
            "nodes": proposal.bundle.nodes,
            "edges": proposal.bundle.edges,
            "events": proposal.bundle.events,
            "metadata": proposal.bundle.metadata,
        },
        "nodes": proposal.nodes,
        "edges": proposal.edges,
        "outline": proposal.outline,
        "toc": proposal.toc,
        "slug_map": proposal.slug_map,
    }

    # For now we write JSON for simplicity.
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote bundle proposal to {args.out}")

    if args.bundle_out:
        args.bundle_out.parent.mkdir(parents=True, exist_ok=True)
        args.bundle_out.write_text(yaml.safe_dump(payload["bundle"]), encoding="utf-8")
        print(f"wrote bundle header to {args.bundle_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
