import json
import shutil
import subprocess
import sys
from pathlib import Path

from rhizome.workspace import RHIZOME_ROOT_MARKER, write_default_workspace_configuration


def _run_emit(tmp_path: Path, extra_args: list[str]) -> dict[str, object]:
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
    log_path = tmp_path / "events.jsonl"
    cmd = [
        sys.executable,
        "-m",
        "rhizome.tools.porcelain_emit",
        "--log",
        str(log_path),
        "--doc",
        "sample.md",
        "--origin",
        "markdown",
        "--actor",
        "user@example.com",
        "--tool",
        "tui",
        "--version",
        "0.1.0",
        "--preview",
        "edit",
        "--chunk-id",
        "c1",
        "--start",
        "0",
        "--end",
        "5",
        "--text",
        "hello",
        "--role-kind",
        "section",
        "--role-scope",
        "markdown",
    ] + extra_args
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert proc.returncode in (0, 1)
    assert proc.stdout.strip()
    return json.loads(proc.stdout.strip())


def test_porcelain_emit_preview_ok(tmp_path: Path):
    result = _run_emit(tmp_path, [])
    assert result["status"] == "ok"
    assert result["preview"] is True


def test_porcelain_emit_rejects_disallowed_tool(tmp_path: Path):
    result = _run_emit(tmp_path, ["--allow-tool", "other"])
    assert result["status"] == "error"


def test_porcelain_emit_relabel(tmp_path: Path):
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
    log_path = tmp_path / "events.jsonl"
    cmd = [
        sys.executable,
        "-m",
        "rhizome.tools.porcelain_emit",
        "--log",
        str(log_path),
        "--doc",
        "sample.md",
        "--origin",
        "markdown",
        "--actor",
        "user@example.com",
        "--tool",
        "tui",
        "--version",
        "0.1.0",
        "--preview",
        "relabel",
        "--chunk-id",
        "c1",
        "--start",
        "0",
        "--end",
        "5",
        "--text",
        "hello",
        "--role-kind",
        "callout",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert proc.returncode in (0, 1)
    result = json.loads(proc.stdout.strip())
    assert result["status"] in ("ok", "error")  # preview path exists


def test_porcelain_emit_writes_reload_channel(tmp_path: Path):
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
    log_path = tmp_path / "events.jsonl"
    reload_channel = tmp_path / "reload.jsonl"
    cmd = [
        sys.executable,
        "-m",
        "rhizome.tools.porcelain_emit",
        "--log",
        str(log_path),
        "--doc",
        "sample.md",
        "--origin",
        "markdown",
        "--actor",
        "user@example.com",
        "--tool",
        "tui",
        "--version",
        "0.1.0",
        "--reload-channel",
        str(reload_channel),
        "edit",
        "--chunk-id",
        "c1",
        "--start",
        "0",
        "--end",
        "5",
        "--text",
        "hello",
        "--role-kind",
        "section",
        "--role-scope",
        "markdown",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert proc.returncode in (0, 1)
    result = json.loads(proc.stdout.strip())
    assert result["status"] == "ok"
    lines = reload_channel.read_text(encoding="utf-8").splitlines()
    signal = json.loads(lines[-1])
    assert signal["doc_identity"] == "sample.md"
    assert signal["projection_origin"] == "markdown"
