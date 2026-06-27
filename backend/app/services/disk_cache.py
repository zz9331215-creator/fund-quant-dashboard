"""Simple disk cache with TTL for AkShare responses."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from app.config import CACHE_DIR


def _cache_path(namespace: str, key: str) -> Path:
    safe = key
    for ch in ('/', '\\', ':', '*', '?', '"', '<', '>', '|'):
        safe = safe.replace(ch, "_")
    d = CACHE_DIR / namespace
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{safe}.json"


def get_cached(namespace: str, key: str, ttl_seconds: int) -> Any | None:
    path = _cache_path(namespace, key)
    if not path.exists():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        if time.time() - payload.get("ts", 0) > ttl_seconds:
            return None
        return payload.get("data")
    except (json.JSONDecodeError, OSError, KeyError):
        return None


def set_cached(namespace: str, key: str, data: Any) -> None:
    path = _cache_path(namespace, key)
    path.write_text(
        json.dumps({"ts": time.time(), "data": data}, ensure_ascii=False, default=str),
        encoding="utf-8",
    )
