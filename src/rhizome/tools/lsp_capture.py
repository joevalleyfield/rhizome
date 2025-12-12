"""Capture LSP folding ranges or document symbols for a file via stdio/TCP."""

from __future__ import annotations

import argparse
import json
import os
import select
import shlex
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path
from queue import Empty, Queue
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

READ_POLL_SECONDS = 0.01
INIT_TIMEOUT_SECONDS = 1.0
REQUEST_TIMEOUT_SECONDS = 1.0


def build_request(method: str, params: Dict[str, Any], *, id: int | None = None) -> bytes:
    payload = {"jsonrpc": "2.0", "method": method, "params": params}
    if id is not None:
        payload["id"] = id
    body = json.dumps(payload).encode("utf-8")
    header = f"Content-Length: {len(body)}\r\n\r\n".encode("ascii")
    return header + body


class MessageFramer:
    """Incremental LSP message framer that tolerates partial reads."""

    def __init__(self) -> None:
        self.buffer = bytearray()

    def feed(self, data: bytes) -> List[Dict[str, Any]]:
        self.buffer.extend(data)
        messages: List[Dict[str, Any]] = []

        while True:
            header_end = self.buffer.find(b"\r\n\r\n")
            if header_end == -1:
                break
            header_block = self.buffer[:header_end].decode("ascii", errors="ignore")
            length = None
            for line in header_block.split("\r\n"):
                if line.lower().startswith("content-length"):
                    length = int(line.split(":", 1)[1].strip())
                    break
            if length is None:
                break
            total_needed = header_end + 4 + length
            if len(self.buffer) < total_needed:
                break
            body = bytes(self.buffer[header_end + 4 : total_needed])
            del self.buffer[:total_needed]
            try:
                messages.append(json.loads(body.decode("utf-8")))
            except json.JSONDecodeError:
                continue
        return messages


class MessagePump:
    """Background reader to drain LSP stdout/tcp streams and surface messages."""

    def __init__(self, reader: Any, *, read_timeout: float = READ_POLL_SECONDS) -> None:
        self.reader = reader
        self.read_timeout = read_timeout
        self.queue: Queue[Dict[str, Any]] = Queue()
        self.stop_event = threading.Event()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.framer = MessageFramer()

    def _run(self) -> None:
        while not self.stop_event.is_set():
            try:
                ready, _, _ = select.select([self.reader], [], [], self.read_timeout)
                if not ready:
                    continue
                if isinstance(self.reader, socket.socket):
                    chunk = self.reader.recv(4096)
                else:
                    chunk = os.read(self.reader.fileno(), 4096)
                if not chunk:
                    break
                for msg in self.framer.feed(chunk):
                    self.queue.put(msg)
            except Exception:
                break

    def start(self) -> None:
        self.framer = MessageFramer()
        self.thread.start()

    def stop(self) -> None:
        self.stop_event.set()
        self.thread.join(timeout=1)

    def wait_for(
        self,
        predicate: Callable[[Dict[str, Any]], bool],
        *,
        timeout: float = REQUEST_TIMEOUT_SECONDS,
    ) -> Optional[Dict[str, Any]]:
        deadline = time.time() + timeout
        while time.time() < deadline:
            remaining = max(0, deadline - time.time())
            try:
                msg = self.queue.get(timeout=remaining)
            except Empty:
                return None
            if predicate(msg):
                return msg
        return None


def capture_folding(
    path: Path,
    language_id: str,
    server_cmd: List[str],
    use_tcp: bool,
    host_override: Optional[str] = None,
    port_override: Optional[int] = None,
) -> Dict[str, Any]:
    proc: Optional[subprocess.Popen[bytes]] = None
    sock: Optional[socket.socket] = None
    reader: Union[Any, socket.socket]
    writer: Optional[Any]

    if use_tcp:
        host = host_override or os.environ.get("LSP_TCP_HOST", "127.0.0.1")
        port = port_override or int(os.environ.get("LSP_TCP_PORT", "2087"))
        proc = subprocess.Popen(
            server_cmd + ["--tcp", "--host", host, "--port", str(port)],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        sock = socket.create_connection((host, port), timeout=5)
        reader = sock
        writer = sock
    else:
        proc = subprocess.Popen(
            server_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
        assert proc.stdin and proc.stdout
        reader = proc.stdout
        writer = proc.stdin

    pump = MessagePump(reader)
    pump.start()

    root_uri = path.resolve().parent.as_uri()
    init = build_request(
        "initialize",
        {
            "processId": None,
            "rootUri": root_uri,
            "capabilities": {
                "textDocument": {
                    "foldingRange": {
                        "dynamicRegistration": False,
                        "lineFoldingOnly": True,
                    },
                },
            },
            "trace": "off",
            "workspaceFolders": [{"uri": root_uri, "name": path.parent.name}],
        },
        id=0,
    )
    payload = init
    writer.sendall(payload) if isinstance(writer, socket.socket) else writer.write(payload)
    if hasattr(writer, "flush"):
        writer.flush()
    pump.wait_for(lambda msg: msg.get("id") == 0 or msg.get("method") == "window/logMessage", timeout=INIT_TIMEOUT_SECONDS)

    initialized = build_request("initialized", {}, id=None)
    payload = initialized
    writer.sendall(payload) if isinstance(writer, socket.socket) else writer.write(payload)
    if hasattr(writer, "flush"):
        writer.flush()

    doc = path.read_text(encoding="utf-8")
    did_open = build_request(
        "textDocument/didOpen",
        {
            "textDocument": {
                "uri": path.resolve().as_uri(),
                "languageId": language_id,
                "version": 1,
                "text": doc,
            }
        },
    )
    payload = did_open
    writer.sendall(payload) if isinstance(writer, socket.socket) else writer.write(payload)
    if hasattr(writer, "flush"):
        writer.flush()

    folding = build_request("textDocument/foldingRange", {"textDocument": {"uri": path.resolve().as_uri()}}, id=1)
    payload = folding
    writer.sendall(payload) if isinstance(writer, socket.socket) else writer.write(payload)
    if hasattr(writer, "flush"):
        writer.flush()

    result: Dict[str, Any] = {"foldingRanges": []}
    msg = pump.wait_for(lambda m: m.get("id") == 1 and "result" in m, timeout=REQUEST_TIMEOUT_SECONDS)
    if msg and isinstance(msg.get("result"), list):
        result["foldingRanges"] = msg["result"]

    pump.stop()
    if sock:
        sock.close()
    if proc:
        proc.kill()
    return result


def capture_document_symbols(
    path: Path,
    language_id: str,
    server_cmd: List[str],
    use_tcp: bool,
    host_override: Optional[str] = None,
    port_override: Optional[int] = None,
) -> Dict[str, Any]:
    """Request document symbols; mirrors capture_folding transport/handshake."""
    payloads = capture_folding(
        path,
        language_id=language_id,
        server_cmd=server_cmd,
        use_tcp=use_tcp,
        host_override=host_override,
        port_override=port_override,
    )
    # Re-run a fresh connection for symbols to keep the helper simple.
    # (We reuse the transport logic but issue a documentSymbol request.)
    proc: Optional[subprocess.Popen[bytes]] = None
    sock: Optional[socket.socket] = None
    reader: Union[Any, socket.socket]
    writer: Optional[Any]

    if use_tcp:
        host = host_override or os.environ.get("LSP_TCP_HOST", "127.0.0.1")
        port = port_override or int(os.environ.get("LSP_TCP_PORT", "2087"))
        proc = subprocess.Popen(
            server_cmd + ["--tcp", "--host", host, "--port", str(port)],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        sock = socket.create_connection((host, port), timeout=5)
        reader = sock
        writer = sock
    else:
        proc = subprocess.Popen(
            server_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
        assert proc.stdin and proc.stdout
        reader = proc.stdout
        writer = proc.stdin

    pump = MessagePump(reader)
    pump.start()

    root_uri = path.resolve().parent.as_uri()
    init = build_request(
        "initialize",
        {
            "processId": None,
            "rootUri": root_uri,
            "capabilities": {"textDocument": {"documentSymbol": {"dynamicRegistration": False}}},
            "trace": "off",
            "workspaceFolders": [{"uri": root_uri, "name": path.parent.name}],
        },
        id=0,
    )
    writer.sendall(init) if isinstance(writer, socket.socket) else writer.write(init)
    if hasattr(writer, "flush"):
        writer.flush()
    pump.wait_for(lambda msg: msg.get("id") == 0 or msg.get("method") == "window/logMessage", timeout=INIT_TIMEOUT_SECONDS)

    initialized = build_request("initialized", {}, id=None)
    writer.sendall(initialized) if isinstance(writer, socket.socket) else writer.write(initialized)
    if hasattr(writer, "flush"):
        writer.flush()

    doc = path.read_text(encoding="utf-8")
    did_open = build_request(
        "textDocument/didOpen",
        {
            "textDocument": {
                "uri": path.resolve().as_uri(),
                "languageId": language_id,
                "version": 1,
                "text": doc,
            }
        },
    )
    writer.sendall(did_open) if isinstance(writer, socket.socket) else writer.write(did_open)
    if hasattr(writer, "flush"):
        writer.flush()

    symbol_req = build_request(
        "textDocument/documentSymbol",
        {"textDocument": {"uri": path.resolve().as_uri()}},
        id=2,
    )
    writer.sendall(symbol_req) if isinstance(writer, socket.socket) else writer.write(symbol_req)
    if hasattr(writer, "flush"):
        writer.flush()

    result: Dict[str, Any] = {"documentSymbols": []}
    msg = pump.wait_for(lambda m: m.get("id") == 2 and "result" in m, timeout=REQUEST_TIMEOUT_SECONDS)
    if msg and isinstance(msg.get("result"), list):
        result["documentSymbols"] = msg["result"]

    pump.stop()
    if sock:
        sock.close()
    if proc:
        proc.kill()
    # Preserve foldingRanges from earlier call if present.
    result.setdefault("foldingRanges", payloads.get("foldingRanges", []))
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Capture folding ranges or document symbols via an LSP server (stdio by default)."
    )
    parser.add_argument("file", type=Path, help="File to request folding ranges for")
    parser.add_argument("--language-id", default="python", help="LSP languageId to send in didOpen")
    parser.add_argument(
        "--server",
        default="node_modules/.bin/pyright-langserver --stdio",
        help=(
            "Server command to run (default: pyright-langserver --stdio). "
            "Most servers, including pylsp, speak stdio by default; use --tcp only when required."
        ),
    )
    parser.add_argument(
        "--tcp",
        action="store_true",
        help="Use TCP transport (for servers like pylsp/jedi-language-server).",
    )
    parser.add_argument("--host", default=None, help="Override TCP host (default 127.0.0.1 or LSP_TCP_HOST).")
    parser.add_argument("--port", type=int, default=None, help="Override TCP port (default 2087 or LSP_TCP_PORT).")
    parser.add_argument(
        "--document-symbols",
        action="store_true",
        help="Request document symbols instead of folding ranges.",
    )
    args = parser.parse_args(argv)

    server_cmd = shlex.split(args.server)
    if args.document_symbols:
        payload = capture_document_symbols(
            args.file,
            language_id=args.language_id,
            server_cmd=server_cmd,
            use_tcp=args.tcp,
            host_override=args.host,
            port_override=args.port,
        )
    else:
        payload = capture_folding(
            args.file,
            language_id=args.language_id,
            server_cmd=server_cmd,
            use_tcp=args.tcp,
            host_override=args.host,
            port_override=args.port,
        )
    json.dump(payload, sys.stdout, indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
