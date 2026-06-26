"""Runtime user holdings store (JSON file + in-memory cache)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.data.portfolio_presets import ALIPAY_PORTFOLIO

_HOLDINGS_FILE = Path(__file__).resolve().parent / "user_holdings.json"
_cache: list[dict[str, Any]] | None = None

FUND_FIELDS = (
    "code",
    "name",
    "category",
    "market_value",
    "daily_pnl",
    "holding_pnl",
    "holding_pnl_pct",
    "cumulative_pnl",
)


def _normalize_fund(raw: dict[str, Any]) -> dict[str, Any]:
    code = str(raw.get("code", "")).strip()
    if not code:
        raise ValueError("fund code required")
    item: dict[str, Any] = {
        "code": code,
        "name": str(raw.get("name", code)).strip() or code,
        "category": str(raw.get("category", "")).strip(),
    }
    for key in ("market_value", "daily_pnl", "holding_pnl", "holding_pnl_pct", "cumulative_pnl", "nav_daily_pct"):
        val = raw.get(key)
        if val is None or val == "":
            item[key] = None
        else:
            item[key] = round(float(val), 2)
    item["daily_source"] = str(raw.get("daily_source", "nav") or "nav")
    for key in ("synced_at", "daily_refreshed_at"):
        val = raw.get(key)
        item[key] = str(val) if val else None
    return item


def get_default_holdings() -> list[dict[str, Any]]:
    return [dict(f) for f in ALIPAY_PORTFOLIO]


def load_holdings() -> list[dict[str, Any]]:
    global _cache
    if _cache is not None:
        return [dict(f) for f in _cache]
    if _HOLDINGS_FILE.exists():
        try:
            data = json.loads(_HOLDINGS_FILE.read_text(encoding="utf-8"))
            funds = data.get("funds") if isinstance(data, dict) else data
            if isinstance(funds, list) and funds:
                _cache = [_normalize_fund(f) for f in funds]
                return [dict(f) for f in _cache]
        except (json.JSONDecodeError, ValueError, TypeError):
            pass
    _cache = get_default_holdings()
    return [dict(f) for f in _cache]


def save_holdings(funds: list[dict[str, Any]]) -> list[dict[str, Any]]:
    global _cache
    normalized = [_normalize_fund(f) for f in funds if f.get("code")]
    _cache = normalized
    payload = {"funds": normalized, "version": 1}
    _HOLDINGS_FILE.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return [dict(f) for f in normalized]


def holdings_by_code(holdings: list[dict[str, Any]] | None = None) -> dict[str, dict[str, Any]]:
    items = holdings if holdings is not None else load_holdings()
    return {f["code"]: f for f in items}


def merge_holdings_override(override: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    if not override:
        return load_holdings()
    return [_normalize_fund(f) for f in override if f.get("code")]
