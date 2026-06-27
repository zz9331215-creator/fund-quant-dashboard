"""Macro intelligence helpers."""

from app.services.macro_intel import (
    _build_scheduled_watch,
    _disclosure_periods,
    _infer_categories,
    _macro_cache_key,
)


def test_macro_cache_key_sanitizable():
    key = _macro_cache_key("zh", "008282", [{"code": "270042"}])
    assert ":" not in key
    assert "008282" in key


def test_infer_qdii_category():
    cats = _infer_categories("Nasdaq100 QDII", None)
    assert "qdii" in cats


def test_scheduled_watch_has_events():
    items = _build_scheduled_watch({"qdii", "growth"}, "zh")
    assert len(items) >= 3
    assert all("date" in i and "why_watch" in i for i in items)


def test_disclosure_periods_non_empty():
    periods = _disclosure_periods()
    assert len(periods) >= 2
