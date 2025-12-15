"""Lightweight recompute orchestration gate for porcelain clients."""

from __future__ import annotations

import threading
import json
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from rhizome.porcelain import reload


class RecomputeGate:
    """Debounce and apply porcelain edits deterministically per doc/projection."""

    def __init__(
        self,
        log_path: Path,
        *,
        debounce_ms: int = 0,
        on_reload: Optional[Callable[[dict], None]] = None,
        reload_channel: Optional[Path] = None,
    ) -> None:
        self.log_path = Path(log_path)
        self.debounce_ms = debounce_ms
        self.on_reload = on_reload
        self.reload_channel = Path(reload_channel) if reload_channel else None
        self._pending: Dict[Tuple[str, str], Tuple[List[Dict[str, object]], dict]] = {}
        self._timers: Dict[Tuple[str, str], threading.Timer] = {}

    def submit(
        self,
        doc_identity: str,
        projection_origin: str,
        events: List[Dict[str, object]],
        *,
        preview: bool = False,
        quarantine: Optional[Path] = None,
        allowed_actors: Optional[List[str]] = None,
        allowed_tools: Optional[List[str]] = None,
    ) -> Dict[str, object]:
        """Queue or apply a batch of events for a document/projection."""

        key = (doc_identity, projection_origin)
        kwargs: dict = {
            "quarantine": quarantine,
            "allowed_actors": allowed_actors,
            "allowed_tools": allowed_tools,
        }
        if preview:
            result = reload.emit_and_recompute(
                self.log_path,
                events,
                preview=True,
                **kwargs,  # type: ignore[arg-type]
            )
            self._emit_reload_signal(key, result, preview=True)
            return result

        if key in self._pending:
            existing_events, existing_kwargs = self._pending[key]
            existing_events.extend(events)
            # Only fill missing trust parameters; do not override existing ones.
            for k, v in kwargs.items():
                if existing_kwargs.get(k) is None and v is not None:
                    existing_kwargs[k] = v
            self._pending[key] = (existing_events, existing_kwargs)
        else:
            self._pending[key] = (list(events), kwargs)
        self._cancel_timer(key)
        if self.debounce_ms <= 0:
            return self._run_apply(key)

        timer = threading.Timer(self.debounce_ms / 1000, self._run_apply, args=(key,))
        self._timers[key] = timer
        timer.start()
        return {"status": "queued", "preview": False}

    def drain(self) -> list[Dict[str, object]]:
        """Apply all pending batches immediately.

        Returns a list of recompute results in the order they were applied.
        """

        results: list[Dict[str, object]] = []
        for key in list(self._pending.keys()):
            results.append(self._run_apply(key))
        return results

    def _run_apply(self, key: Tuple[str, str]) -> Dict[str, object]:
        self._cancel_timer(key)
        pending = self._pending.pop(key, None)
        if pending is None:
            return {"status": "noop"}
        events, kwargs = pending
        result = reload.emit_and_recompute(
            self.log_path,
            events,
            preview=False,
            **kwargs,  # type: ignore[arg-type]
        )
        self._emit_reload_signal(key, result, preview=False)
        return result

    def _cancel_timer(self, key: Tuple[str, str]) -> None:
        timer = self._timers.pop(key, None)
        if timer:
            timer.cancel()

    def _emit_reload_signal(self, key: Tuple[str, str], result: Dict[str, object], *, preview: bool) -> None:
        if result.get("status") != "ok":
            return
        doc_identity, projection_origin = key
        signal = {
            "doc_identity": doc_identity,
            "projection_origin": projection_origin,
            "snapshot_id": result.get("snapshot_id"),
            "canonical_version": result.get("canonical_version"),
            "preview": preview,
        }
        if self.reload_channel:
            try:
                self.reload_channel.parent.mkdir(parents=True, exist_ok=True)
                with self.reload_channel.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(signal, ensure_ascii=False) + "\n")
            except Exception:
                pass
        if self.on_reload is not None:
            try:
                self.on_reload(signal)
            except Exception:
                # Reload signals should not break recompute; swallow callback errors.
                pass
