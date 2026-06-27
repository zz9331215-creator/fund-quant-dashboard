"""Static + computed macro event calendar (FOMC, NFP, Mag7 earnings)."""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from app.i18n import t

_CALENDAR_PATH = Path(__file__).resolve().parent.parent / "data" / "macro_calendar.json"
_calendar_cache: dict[str, Any] | None = None


def _load_calendar() -> dict[str, Any]:
    global _calendar_cache
    if _calendar_cache is None:
        with _CALENDAR_PATH.open(encoding="utf-8") as f:
            _calendar_cache = json.load(f)
    return _calendar_cache


def _first_friday(year: int, month: int) -> datetime:
    d = datetime(year, month, 1)
    offset = (4 - d.weekday()) % 7
    return d + timedelta(days=offset)


def _next_month(year: int, month: int) -> tuple[int, int]:
    if month >= 12:
        return year + 1, 1
    return year, month + 1


def _upcoming_nfp(count: int = 3, from_date: datetime | None = None) -> list[dict[str, Any]]:
    now = (from_date or datetime.now()).replace(hour=0, minute=0, second=0, microsecond=0)
    items: list[dict[str, Any]] = []
    y, m = now.year, now.month
    nfp = _first_friday(y, m)
    if nfp < now:
        y, m = _next_month(y, m)
        nfp = _first_friday(y, m)
    while len(items) < count:
        items.append({
            "event_key": "us_nfp",
            "region": "us",
            "date": nfp.strftime("%Y-%m-%d"),
            "alert_type": "nfp",
            "importance": "high",
        })
        y, m = _next_month(y, m)
        nfp = _first_friday(y, m)
    return items


def _upcoming_fomc(count: int = 4, from_date: datetime | None = None) -> list[dict[str, Any]]:
    now = (from_date or datetime.now()).replace(hour=0, minute=0, second=0, microsecond=0)
    cal = _load_calendar()
    items: list[dict[str, Any]] = []
    for row in cal.get("fomc", []):
        dt = datetime.strptime(row["date"], "%Y-%m-%d")
        if dt >= now:
            items.append({
                "event_key": "us_fed",
                "region": "us",
                "date": row["date"],
                "title_key": row.get("title_key", "macro_event_us_fed"),
                "alert_type": "fomc",
                "importance": "high",
            })
        if len(items) >= count:
            break
    return items


def upcoming_mag7_earnings(count: int = 7, from_date: datetime | None = None) -> list[dict[str, Any]]:
    now = (from_date or datetime.now()).replace(hour=0, minute=0, second=0, microsecond=0)
    cal = _load_calendar()
    items: list[dict[str, Any]] = []
    for row in cal.get("mag7_earnings", []):
        dt = datetime.strptime(row["date"], "%Y-%m-%d")
        if dt >= now:
            items.append({
                "ticker": row["ticker"],
                "stock_code": row["ticker"],
                "stock_name": row["name"],
                "date": row["date"],
                "quarter": row.get("quarter", ""),
                "alert_type": "mag7",
                "region": "us",
                "us_earnings": True,
            })
        if len(items) >= count:
            break
    return items


def calendar_events_for_watch(categories: set[str], lang: str) -> list[dict[str, Any]]:
    """Merge FOMC/NFP/Mag7 into upcoming_watch-shaped rows."""
    events: list[dict[str, Any]] = []
    for row in _upcoming_fomc(3):
        events.append({
            **row,
            "title": t(row.get("title_key", "macro_event_us_fed"), lang),
            "actual": None,
            "forecast": None,
            "previous": None,
            "why_watch": t("macro_watch_us_fed", lang),
            "affected_categories": ["qdii", "growth", "gold", "tech"],
            "scheduled": True,
            "calendar_source": "fomc",
        })
    for row in _upcoming_nfp(2):
        events.append({
            **row,
            "title": t("macro_event_us_nfp", lang),
            "actual": None,
            "forecast": None,
            "previous": None,
            "why_watch": t("macro_watch_us_nfp", lang),
            "affected_categories": ["qdii", "growth", "gold"],
            "scheduled": True,
            "calendar_source": "nfp",
        })
    if "qdii" in categories or "tech" in categories or "chip" in categories:
        for row in upcoming_mag7_earnings(7):
            events.append({
                "event_key": "us_earnings",
                "region": "us",
                "title": f"{row['stock_name']} ({row['ticker']}) {row.get('quarter', '')}".strip(),
                "date": row["date"],
                "actual": None,
                "forecast": None,
                "previous": None,
                "importance": "high",
                "why_watch": t("macro_watch_mag7", lang, name=row["stock_name"], ticker=row["ticker"]),
                "affected_categories": ["qdii", "tech", "chip"],
                "scheduled": True,
                "calendar_source": "mag7",
                "ticker": row["ticker"],
            })
    events.sort(key=lambda x: x["date"])
    return events


def alerts_within_days(days_ahead: int = 3, lang: str = "zh") -> list[dict[str, Any]]:
    """Events happening within the next N days (for desktop alerts)."""
    now = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    cutoff = now + timedelta(days=days_ahead)
    alerts: list[dict[str, Any]] = []

    def add_alert(item: dict, alert_type: str, title: str, body: str):
        dt = datetime.strptime(item["date"], "%Y-%m-%d")
        if now <= dt <= cutoff:
            alerts.append({
                "alert_type": alert_type,
                "date": item["date"],
                "days_until": (dt - now).days,
                "title": title,
                "body": body,
                "importance": "high",
            })

    for row in _upcoming_fomc(6):
        add_alert(
            row,
            "fomc",
            t("macro_alert_fomc_title", lang),
            t("macro_alert_fomc_body", lang, date=row["date"]),
        )
    for row in _upcoming_nfp(3):
        add_alert(
            row,
            "nfp",
            t("macro_alert_nfp_title", lang),
            t("macro_alert_nfp_body", lang, date=row["date"]),
        )
    for row in upcoming_mag7_earnings(14):
        add_alert(
            row,
            "mag7",
            t("macro_alert_mag7_title", lang, name=row["stock_name"]),
            t("macro_alert_mag7_body", lang, ticker=row["ticker"], date=row["date"], quarter=row.get("quarter", "")),
        )

    alerts.sort(key=lambda x: (x["days_until"], x["date"]))
    return alerts
