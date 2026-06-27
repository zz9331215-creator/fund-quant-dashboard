"""Disk cache key sanitization."""

from pathlib import Path

from app.services.disk_cache import _cache_path, set_cached, get_cached


def test_cache_path_windows_unsafe_chars(tmp_path, monkeypatch):
    monkeypatch.setattr("app.services.disk_cache.CACHE_DIR", tmp_path)
    path = _cache_path("macro_intel", "zh:008282")
    assert ":" not in path.name
    set_cached("macro_intel", "zh:008282", {"ok": True})
    assert path.exists()
    data = get_cached("macro_intel", "zh:008282", ttl_seconds=3600)
    assert data == {"ok": True}
