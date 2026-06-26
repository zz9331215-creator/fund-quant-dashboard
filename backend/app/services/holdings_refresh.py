"""Refresh holdings daily P/L from fund NAV; sync Alipay imports."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from app.data.holdings_store import _normalize_fund, save_holdings
from app.services.data_fetcher import get_fund_nav_history, normalize_fund_code

CN_TZ = timezone(timedelta(hours=8))


def _today_cn() -> str:
    return datetime.now(CN_TZ).strftime("%Y-%m-%d")


def _is_alipay_active(fund: dict[str, Any]) -> bool:
    if fund.get("daily_source") != "alipay":
        return False
    synced = fund.get("synced_at")
    if not synced:
        return True
    try:
        day = str(synced)[:10]
        return day == _today_cn()
    except Exception:
        return True


def nav_daily_pct(fund_code: str) -> float | None:
    code = normalize_fund_code(fund_code)
    nav_df = get_fund_nav_history(code, days=10)
    if nav_df is None or nav_df.empty or len(nav_df) < 2:
        return None
    nav = nav_df["nav"]
    current = float(nav.iloc[-1])
    prev = float(nav.iloc[-2])
    if not prev:
        return None
    return round((current / prev - 1) * 100, 2)


def _apply_nav_daily(fund: dict[str, Any], pct: float) -> dict[str, Any]:
    out = dict(fund)
    mv = out.get("market_value")
    out["nav_daily_pct"] = pct
    out["daily_source"] = "nav"
    out["synced_at"] = None
    out["daily_refreshed_at"] = datetime.now(CN_TZ).isoformat(timespec="seconds")
    if mv is not None and mv > 0:
        prev = float(mv) / (1 + pct / 100) if pct != -100 else float(mv)
        out["daily_pnl"] = round(float(mv) - prev, 2)
    return out


def refresh_daily_from_nav(
    funds: list[dict[str, Any]],
    *,
    force: bool = False,
    persist: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    updated: list[dict[str, Any]] = []
    refreshed_codes: list[str] = []
    skipped_codes: list[str] = []
    failed_codes: list[str] = []

    for raw in funds:
        fund = dict(raw)
        code = fund.get("code", "")
        if not force and _is_alipay_active(fund):
            skipped_codes.append(code)
            updated.append(fund)
            continue
        pct = nav_daily_pct(code)
        if pct is None:
            failed_codes.append(code)
            updated.append(fund)
            continue
        refreshed_codes.append(code)
        updated.append(_apply_nav_daily(fund, pct))

    meta = {
        "refreshed_at": datetime.now(CN_TZ).isoformat(timespec="seconds"),
        "refreshed_count": len(refreshed_codes),
        "skipped_alipay_count": len(skipped_codes),
        "failed_count": len(failed_codes),
        "refreshed_codes": refreshed_codes,
        "skipped_codes": skipped_codes,
        "failed_codes": failed_codes,
    }
    if persist:
        updated = save_holdings(updated)
    return updated, meta


def sync_alipay_import(
    current: list[dict[str, Any]],
    imported: list[dict[str, Any]],
    *,
    persist: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    now = datetime.now(CN_TZ).isoformat(timespec="seconds")
    by_code = {f["code"]: dict(f) for f in current if f.get("code")}
    matched: list[str] = []
    added: list[str] = []

    for raw in imported:
        item = _normalize_fund(raw)
        code = item["code"]
        prev = by_code.get(code, {})
        merged = dict(prev)
        for k, v in item.items():
            if k == "code":
                continue
            if v is not None:
                merged[k] = v
        merged["code"] = code
        merged["daily_source"] = "alipay"
        merged["synced_at"] = now
        if code not in by_code:
            added.append(code)
        else:
            matched.append(code)
        by_code[code] = merged

    result = list(by_code.values())
    meta = {
        "synced_at": now,
        "matched_count": len(matched),
        "added_count": len(added),
        "total_count": len(result),
    }
    if persist:
        result = save_holdings(result)
    return result, meta
