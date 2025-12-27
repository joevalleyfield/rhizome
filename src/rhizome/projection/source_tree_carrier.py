"""Source-tree projection carrier materialization."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Optional

from rhizome.graph import BackboneGraph
from rhizome.nodes import dump_node, Node

ORIGIN = "source_tree"
META_SUFFIX = ".meta.yaml"

CARRIER_KIND = "git"
CARRIER_DIRNAME = "worktree"


def carrier_root(workspace_root: Path, projection: str = ORIGIN) -> Path:
    return workspace_root / ".rhizome" / "projections" / projection / CARRIER_DIRNAME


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


def _materialize_nodes(graph: BackboneGraph, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    _clear_worktree(dest)
    for node in graph.nodes.values():
        rel_path = _materialization_path(node)
        path = dest / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        dump_node(node, path)


def materialize_source_tree_carrier(graph: BackboneGraph, workspace_root: Path) -> Optional[str]:
    root = carrier_root(workspace_root)
    _ensure_git_repo(root)
    _materialize_nodes(graph, root)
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
