"""CLI to generate bundle proposals from Markdown files."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rhizome.markdown import parse_markdown_bundle


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert Markdown to bundle proposal")
    parser.add_argument("--md", required=True, type=Path, help="Path to markdown file")
    parser.add_argument("--out", required=True, type=Path, help="Path to write bundle YAML/JSON")

    args = parser.parse_args(argv)

    proposal = parse_markdown_bundle(args.md)

    # For now we write JSON for simplicity.
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(
            {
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
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    print(f"wrote bundle proposal to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
