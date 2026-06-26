"""Position metrics: daily return, sectors, holding P/L."""

from __future__ import annotations

import re
from typing import Any

import pandas as pd

from app.data.portfolio_presets import CATEGORY_SECTOR_ZH, CATEGORY_SECTOR_EN
from app.data.holdings_store import holdings_by_code
from app.i18n import normalize_lang, t
from app.services.fund_context import FundContext

_NAME_SECTOR_RULES: list[tuple[str, str, str]] = [
    (r"\u82af\u7247|\u534a\u5bfc\u4f53|CES", "semiconductor", "\u534a\u5bfc\u4f53"),
    (r"\u673a\u5668\u4eba", "robot", "\u673a\u5668\u4eba"),
    (r"\u4eba\u5de5\u667a\u80fd|AI", "ai", "\u4eba\u5de5\u667a\u80fd"),
    (r"5G|\u901a\u4fe1", "5g", "5G\u901a\u4fe1"),
    (r"\u7eb3\u65af\u8fbe\u514b|\u6807\u666e500|\u7f8e\u80a1|QDII|\u5168\u7403", "us_equity", "\u6d77\u5916\u80a1\u5e02"),
    (r"\u9999\u6e2f|\u6052\u751f", "hk_tech", "\u9999\u6e2f\u79d1\u6280"),
    (r"\u9ec4\u91d1|\u4e0a\u6d77\u91d1", "gold", "\u9ec4\u91d1\u8d35\u91d1\u5c5e"),
    (r"\u767d\u94f6|\u94f6\u8fdb", "silver", "\u767d\u94f6"),
    (r"\u6709\u8272\u91d1\u5c5e", "metal", "\u6709\u8272\u91d1\u5c5e"),
    (r"\u7535\u529b|\u516c\u7528\u4e8b\u4e1a", "utility", "\u7535\u529b\u516c\u7528"),
    (r"\u6cb9\u6c14|\u77f3\u6cb9", "oil", "\u77f3\u6cb9\u5929\u7136\u6c14"),
    (r"\u6e38\u620f|\u52a8\u6f2b", "game", "\u6e38\u620f\u52a8\u6f2b"),
    (r"\u6570\u5b57\u7ecf\u6d4e", "digital", "\u6570\u5b57\u7ecf\u6d4e"),
    (r"\u533b\u7597|\u533b\u836f", "medical", "\u533b\u7597\u5065\u5eb7"),
    (r"\u521b\u65b0|\u6210\u957f", "growth", "\u6210\u957f\u578b"),
    (r"\u7ea2\u5229|\u4f4e\u6ce2", "dividend", "\u7ea2\u5229\u4f4e\u6ce2"),
]


def _calc_nav_daily_return(nav: pd.Series) -> dict[str, float]:
    if len(nav) < 2:
        return {"nav_daily_return_pct": 0.0, "daily_change": 0.0, "current_nav": float(nav.iloc[-1]) if len(nav) else 0.0}
    current = float(nav.iloc[-1])
    prev = float(nav.iloc[-2])
    pct = (current / prev - 1) * 100 if prev else 0.0
    return {
        "nav_daily_return_pct": round(pct, 2),
        "daily_change": round(current - prev, 4),
        "current_nav": round(current, 4),
    }


def _daily_pct_from_pnl(market_value: float | None, daily_pnl: float | None) -> float | None:
    if market_value is None or daily_pnl is None:
        return None
    base = market_value - daily_pnl
    if base <= 0:
        return None
    return round(daily_pnl / base * 100, 2)


def _sectors_from_name(name: str) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for pattern, key, zh_label in _NAME_SECTOR_RULES:
        if re.search(pattern, name, re.I):
            found.append((key, zh_label))
    return found


def _sectors_from_category(category: str) -> tuple[str, str] | None:
    if category in CATEGORY_SECTOR_ZH:
        return category, CATEGORY_SECTOR_ZH[category]
    return None


def resolve_related_sectors(
    ctx: FundContext,
    lang: str = "zh",
    holdings_map: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    lang = normalize_lang(lang)
    hmap = holdings_map or holdings_by_code()
    preset = hmap.get(ctx.code, {})
    category = preset.get("category", "")
    name = ctx.info.get("name", preset.get("name", ""))

    sectors: list[dict[str, str]] = []
    seen: set[str] = set()

    for key, zh in _sectors_from_name(name):
        if key not in seen:
            seen.add(key)
            label = CATEGORY_SECTOR_EN.get(key, zh) if lang == "en" else zh
            sectors.append({"key": key, "label": label})

    cat = _sectors_from_category(category)
    if cat and cat[0] not in seen:
        seen.add(cat[0])
        label = CATEGORY_SECTOR_EN.get(cat[0], cat[1]) if lang == "en" else cat[1]
        sectors.append({"key": cat[0], "label": label})

    top_holdings = []
    if not ctx.holdings.empty:
        for _, row in ctx.holdings.head(3).iterrows():
            top_holdings.append(str(row.get("stock_name", "")))

    primary = sectors[0]["label"] if sectors else t("sector_unknown", lang)

    return {
        "sectors": sectors[:4],
        "primary_sector": primary,
        "category": category,
        "top_holdings": top_holdings,
    }


def resolve_holding_metrics(
    fund_code: str,
    nav_daily_return_pct: float,
    lang: str = "zh",
    holdings_map: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    lang = normalize_lang(lang)
    hmap = holdings_map or holdings_by_code()
    preset = hmap.get(fund_code, {})
    market_value = preset.get("market_value")
    daily_pnl = preset.get("daily_pnl")
    holding_pnl = preset.get("holding_pnl")
    holding_pnl_pct = preset.get("holding_pnl_pct")
    cumulative_pnl = preset.get("cumulative_pnl")

    has_user_data = market_value is not None or daily_pnl is not None

    daily_return_pct = _daily_pct_from_pnl(market_value, daily_pnl)
    if daily_return_pct is None and holding_pnl_pct is not None and daily_pnl is not None:
        daily_return_pct = None
    if daily_return_pct is None and has_user_data:
        daily_return_pct = nav_daily_return_pct

    return {
        "has_user_data": has_user_data,
        "market_value": market_value,
        "daily_pnl": daily_pnl,
        "daily_return_pct": daily_return_pct,
        "nav_daily_return_pct": nav_daily_return_pct,
        "holding_pnl": holding_pnl,
        "holding_pnl_pct": holding_pnl_pct,
        "cumulative_pnl": cumulative_pnl,
        "source": t("holding_source_alipay", lang) if has_user_data else t("holding_source_nav", lang),
    }


def build_position_metrics(
    ctx: FundContext,
    lang: str = "zh",
    holdings_map: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    nav = ctx.nav["nav"]
    nav_daily = _calc_nav_daily_return(nav)
    holding = resolve_holding_metrics(ctx.code, nav_daily["nav_daily_return_pct"], lang, holdings_map)
    sectors = resolve_related_sectors(ctx, lang, holdings_map)

    daily_return_pct = holding.get("daily_return_pct")
    if holding.get("has_user_data") and holding.get("daily_pnl") is not None:
        daily_return_pct = holding.get("daily_return_pct") or daily_return_pct

    return {
        **nav_daily,
        "daily_return_pct": daily_return_pct if daily_return_pct is not None else nav_daily["nav_daily_return_pct"],
        "daily_pnl": holding.get("daily_pnl"),
        **sectors,
        "holding": holding,
    }
