from __future__ import annotations

from pathlib import Path


def test_append_events_usage_is_gated() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    src_root = repo_root / "src"
    allowed = {
        src_root / "rhizome" / "event_log.py",
        src_root / "rhizome" / "tools" / "recompute.py",
    }

    offenders: list[str] = []
    for path in src_root.rglob("*.py"):
        if path in allowed:
            continue
        if "append_events(" in path.read_text(encoding="utf-8"):
            offenders.append(str(path.relative_to(repo_root)))

    assert not offenders, f"append_events found outside recompute gate: {offenders}"
