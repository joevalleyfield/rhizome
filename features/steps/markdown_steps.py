from __future__ import annotations

import json
from pathlib import Path

from behave import given, then, when


@given('a markdown file at "{md_path}"')
def step_given_markdown(context, md_path):  # type: ignore[no-untyped-def]
    context.md_path = Path(md_path).resolve()
    assert context.md_path.exists(), f"Markdown file missing: {context.md_path}"


@given('I run the markdown bundle CLI into "{out_path}"')
@when('I run the markdown bundle CLI into "{out_path}"')
def step_when_markdown_bundle_cli(context, out_path):  # type: ignore[no-untyped-def]
    context.out_path = Path(out_path).resolve()
    context.out_path.parent.mkdir(parents=True, exist_ok=True)
    import subprocess

    subprocess.run(
        [
            "python",
            "-m",
            "rhizome.tools.markdown_bundle",
            "--md",
            str(context.md_path),
            "--out",
            str(context.out_path),
        ],
        check=True,
    )
    if hasattr(context, "cleanup_paths"):
        context.cleanup_paths.append(context.out_path)
        context.cleanup_paths.append(context.out_path.parent)


@then("the bundle proposal exists with {nodes:d} nodes and {edges:d} edges")
def step_then_bundle_proposal(context, nodes, edges):  # type: ignore[no-untyped-def]
    assert context.out_path.exists(), "bundle proposal missing"
    data = json.loads(context.out_path.read_text(encoding="utf-8"))
    bundle = data.get("bundle", {})
    assert len(bundle.get("nodes", [])) == nodes
    assert len(bundle.get("edges", [])) == edges
    assert "outline" in data and "toc" in data
