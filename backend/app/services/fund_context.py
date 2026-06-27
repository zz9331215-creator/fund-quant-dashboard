"""Cached fund data bundle - load once per analysis."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from app.services.data_fetcher import (
    get_fund_basic_info,
    get_fund_holdings_with_meta,
    get_fund_nav_history_with_meta,
    normalize_fund_code,
)

_CACHE: dict[str, tuple["FundContext", float]] = {}
LIVE_CACHE_TTL = 3600
MOCK_CACHE_TTL = 300


@dataclass
class FundContext:
    code: str
    info: dict[str, Any]
    nav: pd.DataFrame
    holdings: pd.DataFrame
    provenance: dict[str, Any] = field(default_factory=dict)


def _is_mock_ctx(ctx: FundContext) -> bool:
    p = ctx.provenance
    return p.get("nav_source") == "mock" or p.get("holdings_source") in ("mock", "qdii_proxy")


def _cache_valid(ctx: FundContext, cached_at: float) -> bool:
    ttl = MOCK_CACHE_TTL if _is_mock_ctx(ctx) else LIVE_CACHE_TTL
    return time.time() - cached_at < ttl


def load_fund_context(fund_code: str, *, use_cache: bool = True, force_refresh: bool = False) -> FundContext:
    code = normalize_fund_code(fund_code)
    if use_cache and not force_refresh and code in _CACHE:
        ctx, cached_at = _CACHE[code]
        if _cache_valid(ctx, cached_at):
            return ctx
        del _CACHE[code]

    info, info_source = get_fund_basic_info(code)
    nav, nav_meta = get_fund_nav_history_with_meta(code)
    holdings, holdings_meta = get_fund_holdings_with_meta(code, info)

    provenance = {
        "info_source": info_source,
        **nav_meta,
        **holdings_meta,
        "value_layer_estimated": True,
    }

    ctx = FundContext(
        code=code,
        info=info,
        nav=nav,
        holdings=holdings,
        provenance=provenance,
    )
    if use_cache:
        _CACHE[code] = (ctx, time.time())
    return ctx


def clear_fund_cache(code: str | None = None) -> None:
    if code is None:
        _CACHE.clear()
        return
    _CACHE.pop(normalize_fund_code(code), None)


def build_data_quality(ctx: FundContext, lang: str = "zh") -> dict[str, Any]:
    p = ctx.provenance
    warnings: list[str] = []
    level = "ok"

    if p.get("nav_source") == "mock":
        warnings.append("nav_mock")
        level = "warn"
    if p.get("holdings_source") == "mock":
        warnings.append("holdings_mock")
        level = "warn"
    if p.get("holdings_source") == "qdii_proxy":
        warnings.append("holdings_qdii_proxy")
        level = "warn"
    if p.get("value_layer_estimated"):
        warnings.append("value_estimated")

    if p.get("nav_source") == "mock" and p.get("holdings_source") in ("mock", "qdii_proxy"):
        level = "critical"

    return {
        "level": level,
        "warnings": warnings,
        "provenance": p,
    }
