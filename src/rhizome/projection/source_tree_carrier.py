"""Source-tree projection carrier materialization."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import List, Optional

import json

from rhizome.graph import BackboneGraph
from rhizome.nodes import dump_node, Node

ORIGIN = "source_tree"
META_SUFFIX = ".meta.yaml"

CARRIER_KIND = "git"
CARRIER_DIRNAME = "worktree"
DIAGNOSTICS_FILENAME = "diagnostics.jsonl"


def carrier_root(workspace_root: Path, projection: str = ORIGIN) -> Path:
    return workspace_root / ".rhizome" / "projections" / projection / CARRIER_DIRNAME


def diagnostics_path(workspace_root: Path, projection: str = ORIGIN) -> Path:
    return workspace_root / ".rhizome" / "projections" / projection / DIAGNOSTICS_FILENAME


def _run_git(args: list[str], *, cwd: Path) -> subprocess.CompletedProcess[str]:
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": os.environ.get("GIT_AUTHOR_NAME", "Rhizome"),
        "GIT_AUTHOR_EMAIL": os.environ.get("GIT_AUTHOR_EMAIL", "rhizome@local"),
        "GIT_COMMITTER_NAME": os.environ.get("GIT_COMMITTER_NAME", "Rhizome"),
        "GIT_COMMITTER_EMAIL": os.environ.get("GIT_COMMITTER_EMAIL", "rhizome@local"),
    }
    return subprocess.run(  # nosec: B603
        ["git", *args],
        cwd=str(cwd),
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )


def _ensure_git_repo(root: Path) -> None:
    if (root / ".git").exists():
        return
    root.mkdir(parents=True, exist_ok=True)
    _run_git(["init"], cwd=root)


def _clear_worktree(dest: Path) -> None:
    if not dest.exists():
        return
    for child in dest.iterdir():
        if child.name == ".git":
            continue
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()


def _slugify(text: str) -> str:
    slug = "".join(ch if ch.isalnum() or ch == "-" else "-" for ch in text.strip().lower())
    return "-".join(part for part in slug.split("-") if part)


def _fallback_anchor(node: Node) -> str:
    base = _slugify(node.name or "")
    if not base:
        base = "node"
    if node.id:
        return f"{base}-{node.id[:8]}"
    return base


def _materialization_path(node: Node) -> Path:
    hints = node.meta.projection_hints or {}
    rel_path = hints.get("path")
    if isinstance(rel_path, str) and rel_path:
        path = Path(rel_path)
        if not path.name.endswith(META_SUFFIX):
            path = path.with_suffix(META_SUFFIX)
        return path
    anchor = _fallback_anchor(node)
    return Path("nodes") / "fallback" / node.type / f"{anchor}{META_SUFFIX}"


def _fallback_diagnostic(node: Node, rel_path: Path) -> dict:
    return {
        "projection_origin": ORIGIN,
        "finding": {
            "rule_id": "SOURCE_TREE_FALLBACK_REPRESENTATION",
            "message": "node materialized via fallback representation",
            "severity": "warning",
            "node_id": node.id,
            "node_type": node.type,
            "path": rel_path.as_posix(),
        },
    }


def _write_diagnostics(path: Path, diagnostics: List[dict]) -> None:
    if not diagnostics:
        if path.exists():
            path.unlink()
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = "\n".join(json.dumps(entry) for entry in diagnostics) + "\n"
    path.write_text(payload, encoding="utf-8")


def _materialize_nodes(graph: BackboneGraph, dest: Path) -> List[dict]:
    dest.mkdir(parents=True, exist_ok=True)
    _clear_worktree(dest)
    diagnostics: List[dict] = []
    for node in graph.nodes.values():
        hints = node.meta.projection_hints or {}
        rel_path = _materialization_path(node)
        if not hints.get("path"):
            diagnostics.append(_fallback_diagnostic(node, rel_path))
        path = dest / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        dump_node(node, path)
    return diagnostics


def materialize_source_tree_carrier(graph: BackboneGraph, workspace_root: Path) -> Optional[str]:
    root = carrier_root(workspace_root)
    _ensure_git_repo(root)
    diagnostics = _materialize_nodes(graph, root)
    _write_diagnostics(diagnostics_path(workspace_root), diagnostics)
    _run_git(["add", "-A"], cwd=root)
    status = _run_git(["status", "--porcelain"], cwd=root).stdout.strip()
    if not status:
        try:
            result = _run_git(["rev-parse", "HEAD"], cwd=root)
            return result.stdout.strip()
        except subprocess.CalledProcessError:
            _run_git(["commit", "--allow-empty", "-m", "rhizome: initialize source-tree"], cwd=root)
            result = _run_git(["rev-parse", "HEAD"], cwd=root)
            return result.stdout.strip()
    _run_git(["commit", "-m", "rhizome: advance source-tree"], cwd=root)
    result = _run_git(["rev-parse", "HEAD"], cwd=root)
    return result.stdout.strip()
