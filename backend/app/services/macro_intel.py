"""US/China macro intelligence: releases, calendar, headlines, fund impact."""

from __future__ import annotations

from concurrent.futures import as_completed
from datetime import datetime, timedelta
from typing import Any

import pandas as pd

from app.i18n import t
from app.services.macro_calendar import calendar_events_for_watch, upcoming_mag7_earnings
from app.services.data_fetcher import _executor, _safe_call
from app.services.disk_cache import get_cached, set_cached
from app.services.fund_context import FundContext

try:
    import akshare as ak
except ImportError:
    ak = None

MACRO_INTEL_TTL = 1800
MACRO_HEADLINES_TTL = 900
DISCLOSURE_TTL = 86400
MACRO_FETCH_WORKERS = 6

CORE_EVENT_KEYS = {"us_fed", "us_nfp", "us_cpi", "cn_pmi", "cn_cpi"}

MACRO_SERIES: list[dict[str, Any]] = [
    {"key": "us_fed", "region": "us", "fn": "macro_bank_usa_interest_rate", "importance": "high"},
    {"key": "us_nfp", "region": "us", "fn": "macro_usa_non_farm", "importance": "high"},
    {"key": "us_cpi", "region": "us", "fn": "macro_usa_cpi_yoy", "importance": "high"},
    {"key": "us_unemployment", "region": "us", "fn": "macro_usa_unemployment_rate", "importance": "medium"},
    {"key": "us_pmi", "region": "us", "fn": "macro_usa_ism_pmi", "importance": "medium"},
    {"key": "cn_cpi", "region": "cn", "fn": "macro_china_cpi_yearly", "importance": "high"},
    {"key": "cn_pmi", "region": "cn", "fn": "macro_china_cx_pmi_yearly", "importance": "high"},
    {"key": "cn_lpr", "region": "cn", "fn": "macro_bank_china_interest_rate", "importance": "high"},
]

CATEGORY_EVENTS: dict[str, list[str]] = {
    "qdii": ["us_fed", "us_nfp", "us_cpi", "us_unemployment", "us_pmi"],
    "chip": ["us_fed", "us_cpi", "us_nfp", "cn_pmi"],
    "tech": ["us_fed", "cn_pmi", "cn_cpi", "us_cpi"],
    "gold": ["us_fed", "us_cpi", "us_nfp"],
    "commodity": ["cn_pmi", "cn_cpi", "us_cpi"],
    "growth": ["us_fed", "cn_pmi", "cn_cpi", "us_cpi"],
    "theme": ["cn_pmi", "us_fed", "us_cpi"],
    "utility": ["cn_cpi", "cn_lpr"],
    "medical": ["us_fed", "cn_cpi"],
}


def _macro_cache_key(lang: str, fund_code: str, portfolio_funds: list[dict] | None = None) -> str:
    codes = ",".join(sorted({str(f.get("code", "")) for f in (portfolio_funds or []) if f.get("code")}))
    base = f"{lang}_{fund_code.strip()}"
    return f"{base}_p_{codes[:96]}" if codes else base


def get_macro_intel_if_cached(
    fund_code: str,
    lang: str = "zh",
    portfolio_funds: list[dict] | None = None,
) -> dict[str, Any]:
    """Return cached macro payload only; never triggers network I/O."""
    lang = lang if lang in ("zh", "en") else "zh"
    return get_cached("macro_intel", _macro_cache_key(lang, fund_code, portfolio_funds), MACRO_INTEL_TTL) or {}


def _load_macro_context(fund_code: str) -> FundContext | None:
    """Lightweight fund bundle for macro (no full NAV history)."""
    try:
        from app.services.data_fetcher import get_fund_basic_info, get_fund_holdings_with_meta

        info, _ = get_fund_basic_info(fund_code)
        holdings, _ = get_fund_holdings_with_meta(fund_code, info)
        return FundContext(code=fund_code, info=info, nav=pd.DataFrame(), holdings=holdings)
    except Exception:
        return None


def _disclosure_periods(now: datetime | None = None) -> list[str]:
    now = now or datetime.now()
    y = now.year
    m = now.month
    if m <= 3:
        return [f"{y - 1}\u5e74\u62a5", f"{y}\u4e00\u5b63"]
    if m <= 7:
        return [f"{y}\u4e00\u5b63", f"{y}\u534a\u5e74\u62a5"]
    if m <= 10:
        return [f"{y}\u534a\u5e74\u62a5", f"{y}\u4e09\u5b63"]
    return [f"{y}\u4e09\u5b63", f"{y}\u5e74\u62a5"]


def _fetch_disclosure_dates(stock_codes: list[str]) -> dict[str, str]:
    if not stock_codes or ak is None:
        return {}
    targets = {c.zfill(6) for c in stock_codes}
    found: dict[str, str] = {}
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    for period in _disclosure_periods():
        if len(found) >= len(targets):
            break
        cached = get_cached("disclosure", period, DISCLOSURE_TTL)
        if cached and cached.get("rows"):
            df = pd.DataFrame(cached["rows"])
        else:
            df = _safe_call(ak.stock_report_disclosure, market="\u6caa\u6df1\u4eac", period=period, timeout=20)
            if df is None or df.empty:
                continue
            set_cached("disclosure", period, {"rows": df.to_dict(orient="list")})

        code_col = df.columns[0]
        date_cols = list(df.columns[2:7]) if len(df.columns) > 2 else []
        for _, row in df.iterrows():
            code = str(row[code_col]).zfill(6)
            if code not in targets or code in found:
                continue
            best: datetime | None = None
            for col in date_cols:
                dt = _parse_date(row[col])
                if dt and (best is None or dt < best):
                    if dt >= today - timedelta(days=30):
                        best = dt
            if best:
                found[code] = best.strftime("%Y-%m-%d")
    return found


def _num(val) -> float | None:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return None
    try:
        return round(float(val), 2)
    except (TypeError, ValueError):
        return None


def _parse_date(raw) -> datetime | None:
    if raw is None or (isinstance(raw, float) and pd.isna(raw)):
        return None
    try:
        return pd.to_datetime(raw).to_pydatetime()
    except Exception:
        return None


def _fetch_df(fn_name: str) -> pd.DataFrame | None:
    cached = get_cached("macro_series", fn_name, MACRO_INTEL_TTL)
    if cached and cached.get("rows"):
        return pd.DataFrame(cached["rows"])

    if ak is None:
        return None
    fn = getattr(ak, fn_name, None)
    if fn is None:
        return None
    df = _safe_call(fn, timeout=10)
    if df is None or df.empty or len(df.columns) < 5:
        return None
    set_cached("macro_series", fn_name, {"rows": df.tail(40).to_dict(orient="list")})
    return df


def _first_friday(year: int, month: int) -> datetime:
    d = datetime(year, month, 1)
    offset = (4 - d.weekday()) % 7
    return d + timedelta(days=offset)


def _next_month(year: int, month: int) -> tuple[int, int]:
    if month >= 12:
        return year + 1, 1
    return year, month + 1


def _build_scheduled_watch(categories: set[str], lang: str) -> list[dict]:
    """Recurring macro calendar when live feeds lack future rows."""
    now = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    relevant = set()
    for cat in categories:
        relevant.update(CATEGORY_EVENTS.get(cat, []))
    relevant.update(CORE_EVENT_KEYS)

    scheduled: list[dict] = []

    def add(event_key: str, region: str, when: datetime, importance: str = "high"):
        if event_key not in relevant:
            return
        scheduled.append({
            "event_key": event_key,
            "region": region,
            "title": t(f"macro_event_{event_key}", lang),
            "date": when.strftime("%Y-%m-%d"),
            "actual": None,
            "forecast": None,
            "previous": None,
            "importance": importance,
            "why_watch": t(f"macro_watch_{event_key}", lang),
            "affected_categories": _categories_for_event(event_key),
            "scheduled": True,
            "calendar_source": "heuristic",
        })

    y, m = now.year, now.month
    nfp = _first_friday(y, m)
    if nfp < now:
        y, m = _next_month(y, m)
        nfp = _first_friday(y, m)
    # NFP/FOMC come from macro_calendar.json via calendar_events_for_watch

    cpi_day = datetime(now.year, now.month, 12)
    if cpi_day < now:
        ny, nm = _next_month(now.year, now.month)
        cpi_day = datetime(ny, nm, 12)
    add("us_cpi", "us", cpi_day)

    lpr_day = datetime(now.year, now.month, 20)
    if lpr_day < now:
        ny, nm = _next_month(now.year, now.month)
        lpr_day = datetime(ny, nm, 20)
    add("cn_lpr", "cn", lpr_day)

    pmi_y, pmi_m = _next_month(now.year, now.month)
    add("cn_pmi", "cn", datetime(pmi_y, pmi_m, 1))

    add("cn_pmi", "cn", datetime(pmi_y, pmi_m, 1))

    scheduled.sort(key=lambda x: x["date"])
    return scheduled[:6]


def _dedupe_upcoming(events: list[dict]) -> list[dict]:
    """Prefer calendar-sourced rows over heuristic duplicates."""
    best: dict[tuple, dict] = {}
    priority = {"mag7": 3, "fomc": 3, "nfp": 2, "calendar": 2, "heuristic": 1}

    def score(item: dict) -> int:
        src = item.get("calendar_source") or ("heuristic" if item.get("scheduled") else "live")
        if src == "mag7":
            return priority["mag7"]
        if item.get("event_key") == "us_fed" and src == "fomc":
            return priority["fomc"]
        if item.get("event_key") == "us_nfp" and src == "nfp":
            return priority["nfp"]
        if item.get("calendar_source"):
            return priority["calendar"]
        return priority["heuristic"]

    for item in events:
        key = (item.get("event_key"), item.get("date"), item.get("ticker"))
        existing = best.get(key)
        if existing is None or score(item) >= score(existing):
            best[key] = item

    deduped = list(best.values())
    deduped.sort(key=lambda x: x["date"])
    return deduped


def _rows_from_df(df: pd.DataFrame, series_key: str, region: str, lang: str) -> tuple[list[dict], list[dict]]:
    """Return (recent_releases, upcoming_watch) from standard AkShare macro table."""
    recent: list[dict] = []
    upcoming: list[dict] = []
    cols = df.columns.tolist()
    title_col = cols[0]

    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    for _, row in df.tail(24).iterrows():
        dt = _parse_date(row.iloc[1])
        if not dt:
            continue
        actual = _num(row.iloc[2])
        forecast = _num(row.iloc[3])
        previous = _num(row.iloc[4])
        title = str(row[title_col]) if pd.notna(row[title_col]) else t(f"macro_event_{series_key}", lang)

        base = {
            "event_key": series_key,
            "region": region,
            "title": title,
            "date": dt.strftime("%Y-%m-%d"),
            "actual": actual,
            "forecast": forecast,
            "previous": previous,
            "importance": next(s["importance"] for s in MACRO_SERIES if s["key"] == series_key),
        }

        if actual is not None and dt <= today + timedelta(days=1):
            item = {
                **base,
                "impact": _impact_text(series_key, actual, forecast, previous, lang),
                "fund_impact": t(f"macro_fund_impact_{series_key}", lang),
            }
            recent.append(item)
        elif actual is None and dt >= today - timedelta(days=1):
            item = {
                **base,
                "why_watch": t(f"macro_watch_{series_key}", lang),
                "affected_categories": _categories_for_event(series_key),
            }
            upcoming.append(item)

    recent.sort(key=lambda x: x["date"], reverse=True)
    upcoming.sort(key=lambda x: x["date"])
    return recent[:2], upcoming[:2]


def _categories_for_event(event_key: str) -> list[str]:
    out = []
    for cat, keys in CATEGORY_EVENTS.items():
        if event_key in keys:
            out.append(cat)
    return out


def _impact_text(key: str, actual: float, forecast: float | None, previous: float | None, lang: str) -> str:
    beat = forecast is not None and actual > forecast
    miss = forecast is not None and actual < forecast
    if key == "us_fed":
        return t("macro_impact_fed_hold", lang, rate=actual)
    if key == "us_nfp":
        if beat:
            return t("macro_impact_nfp_strong", lang, actual=actual)
        if miss:
            return t("macro_impact_nfp_weak", lang, actual=actual)
        return t("macro_impact_nfp_inline", lang, actual=actual)
    if key == "us_cpi":
        if actual >= 3.0:
            return t("macro_impact_cpi_high", lang, actual=actual)
        return t("macro_impact_cpi_moderate", lang, actual=actual)
    if key == "cn_pmi":
        if actual >= 50:
            return t("macro_impact_pmi_expansion", lang, actual=actual)
        return t("macro_impact_pmi_contraction", lang, actual=actual)
    if key == "cn_cpi":
        return t("macro_impact_cn_cpi", lang, actual=actual)
    if key == "us_unemployment":
        return t("macro_impact_unemployment", lang, actual=actual)
    return t("macro_impact_generic", lang, actual=actual)


def _fetch_headlines(lang: str, limit: int = 8) -> list[dict]:
    cached = get_cached("macro_headlines", lang, MACRO_HEADLINES_TTL)
    if cached:
        return cached

    headlines: list[dict] = []
    if ak is None:
        return headlines

    try:
        df = _safe_call(ak.stock_news_main_cx, timeout=10)
        if df is not None and not df.empty:
            for _, row in df.head(limit).iterrows():
                title = str(row.get("summary") or row.iloc[1] if len(row) > 1 else "")
                url = str(row.get("url") or "")
                tag = str(row.get("tag") or "macro")
                if not title:
                    continue
                headlines.append({
                    "region": "cn",
                    "title": title[:120],
                    "source": "Caixin",
                    "url": url,
                    "tags": [tag],
                    "fund_relevance": t("macro_headline_cn_policy", lang),
                })
    except Exception:
        pass

    us_items = [
        {
            "region": "us",
            "title": t("macro_headline_us_fed_title", lang),
            "source": t("macro_source_calendar", lang),
            "url": "",
            "tags": ["fed", "rates"],
            "fund_relevance": t("macro_headline_us_fed_rel", lang),
        },
        {
            "region": "us",
            "title": t("macro_headline_us_nfp_title", lang),
            "source": t("macro_source_calendar", lang),
            "url": "",
            "tags": ["nfp", "employment"],
            "fund_relevance": t("macro_headline_us_nfp_rel", lang),
        },
        {
            "region": "us",
            "title": t("macro_headline_us_earnings_title", lang),
            "source": t("macro_source_earnings", lang),
            "url": "",
            "tags": ["earnings", "mag7"],
            "fund_relevance": t("macro_headline_us_earnings_rel", lang),
        },
    ]
    headlines.extend(us_items)
    result = headlines[: limit + 3]
    set_cached("macro_headlines", lang, result)
    return result


def _holdings_watch(ctx: FundContext | None, lang: str, categories: set[str] | None = None) -> list[dict]:
    items: list[dict] = []
    if ctx is not None and ctx.holdings is not None and not ctx.holdings.empty:
        stock_codes = [
            str(row.get("stock_code", "")).zfill(6)
            for _, row in ctx.holdings.head(5).iterrows()
        ]
        disclosure_dates = _fetch_disclosure_dates(stock_codes)
        for _, row in ctx.holdings.head(5).iterrows():
            code = str(row.get("stock_code", "")).zfill(6)
            name = str(row.get("stock_name") or code)
            weight = _num(row.get("weight"))
            report_date = disclosure_dates.get(code)
            if report_date:
                reason = t("macro_holdings_earnings_date", lang, name=name, date=report_date)
            else:
                reason = t("macro_holdings_earnings_watch", lang, name=name)
            items.append({
                "stock_code": code,
                "stock_name": name,
                "weight_pct": weight,
                "report_date": report_date,
                "reason": reason,
            })

    if "qdii" in (categories or set()):
        for mag in _mag7_earnings_reminders(lang):
            items.append(mag)
    return items[:12]


def _mag7_earnings_reminders(lang: str) -> list[dict]:
    """Individual Mag7 earnings with scheduled dates."""
    items: list[dict] = []
    for row in upcoming_mag7_earnings(7):
        items.append({
            "stock_code": row["ticker"],
            "stock_name": row["stock_name"],
            "weight_pct": None,
            "report_date": row["date"],
            "quarter": row.get("quarter", ""),
            "reason": t("macro_mag7_earnings_date", lang, name=row["stock_name"], ticker=row["ticker"], date=row["date"], quarter=row.get("quarter", "")),
            "us_earnings": True,
        })
    return items


def _infer_categories(fund_name: str, portfolio_funds: list[dict] | None) -> set[str]:
    cats: set[str] = set()
    for f in portfolio_funds or []:
        c = f.get("category")
        if c:
            cats.add(str(c))
    name = fund_name or ""
    hints = [
        ("qdii", ["qdii", "QDII", "Nasdaq", "S&P", "\u7eb3\u65af\u8fbe\u514b", "\u6807\u666e", "\u7f8e\u80a1", "\u6052\u751f\u79d1\u6280"]),
        ("chip", ["\u534a\u5bfc\u4f53", "\u82af\u7247", "CES"]),
        ("tech", ["\u79d1\u6280", "\u673a\u5668\u4eba", "AI", "\u4eba\u5de5\u667a\u80fd"]),
        ("gold", ["\u9ec4\u91d1", "\u8d35\u91d1\u5c5e"]),
        ("commodity", ["\u6709\u8272", "\u5927\u5b97", "\u5546\u54c1", "\u77f3\u6cb9"]),
        ("medical", ["\u533b\u7597", "\u533b\u836f", "\u5065\u5eb7"]),
    ]
    for cat, keys in hints:
        if any(k in name for k in keys):
            cats.add(cat)
    return cats or {"growth"}


def _fund_notes(categories: set[str], lang: str) -> list[str]:
    notes = []
    for cat in sorted(categories):
        key = f"macro_note_{cat}"
        msg = t(key, lang)
        if msg != key:
            notes.append(msg)
    if not notes:
        notes.append(t("macro_note_growth", lang))
    return notes


def _build_outlook(recent: list[dict], categories: set[str], lang: str) -> dict:
    score = 0
    drivers: list[str] = []
    for item in recent:
        key = item.get("event_key")
        actual = item.get("actual")
        if key == "us_fed" and actual is not None and actual >= 4.25:
            score -= 1
            drivers.append(t("macro_driver_fed_tight", lang))
        if key == "us_cpi" and actual is not None and actual >= 3.0:
            score -= 1
            drivers.append(t("macro_driver_cpi_sticky", lang))
        if key == "us_nfp" and actual is not None and item.get("forecast") is not None:
            if actual > item["forecast"]:
                score -= 1
                drivers.append(t("macro_driver_nfp_hot", lang))
        if key == "cn_pmi" and actual is not None:
            if actual >= 50:
                score += 1
                drivers.append(t("macro_driver_cn_pmi_ok", lang))
            else:
                score -= 1
                drivers.append(t("macro_driver_cn_pmi_weak", lang))

    if "qdii" in categories:
        if score <= -2:
            bias, summary = "cautious", t("macro_outlook_qdii_cautious", lang)
        elif score >= 1:
            bias, summary = "positive", t("macro_outlook_qdii_positive", lang)
        else:
            bias, summary = "neutral", t("macro_outlook_qdii_neutral", lang)
    elif "chip" in categories or "tech" in categories:
        bias = "cautious" if score <= -1 else "neutral"
        summary = t("macro_outlook_tech", lang, bias=t(f"macro_bias_{bias}", lang))
    elif "gold" in categories:
        bias = "positive" if score <= -1 else "neutral"
        summary = t("macro_outlook_gold", lang)
    else:
        if score >= 1:
            bias, summary = "positive", t("macro_outlook_general_positive", lang)
        elif score <= -1:
            bias, summary = "cautious", t("macro_outlook_general_cautious", lang)
        else:
            bias, summary = "neutral", t("macro_outlook_general_neutral", lang)

    return {
        "summary": summary,
        "bias": bias,
        "horizon": t("macro_horizon", lang),
        "drivers": drivers[:4] or [t("macro_driver_default", lang)],
    }


def _series_for_categories(categories: set[str]) -> list[dict]:
    keys = set(CORE_EVENT_KEYS)
    for cat in categories:
        keys.update(CATEGORY_EVENTS.get(cat, []))
    return [s for s in MACRO_SERIES if s["key"] in keys]


def _fetch_series_rows(series: dict, lang: str) -> tuple[list[dict], list[dict]]:
    df = _fetch_df(series["fn"])
    if df is None:
        return [], []
    return _rows_from_df(df, series["key"], series["region"], lang)


def _fetch_all_macro_rows(categories: set[str], lang: str) -> tuple[list[dict], list[dict]]:
    series_list = _series_for_categories(categories)
    recent: list[dict] = []
    upcoming: list[dict] = []
    futures = [_executor.submit(_fetch_series_rows, s, lang) for s in series_list]
    for fut in as_completed(futures):
        try:
            r, u = fut.result()
            recent.extend(r)
            upcoming.extend(u)
        except Exception:
            continue
    return recent, upcoming


def build_macro_intel(
    fund_code: str,
    lang: str = "zh",
    ctx: FundContext | None = None,
    portfolio_funds: list[dict] | None = None,
    *,
    use_cache: bool = True,
) -> dict[str, Any]:
    lang = lang if lang in ("zh", "en") else "zh"
    cache_key = _macro_cache_key(lang, fund_code, portfolio_funds)
    if use_cache:
        cached = get_cached("macro_intel", cache_key, MACRO_INTEL_TTL)
        if cached:
            return cached

    if ctx is None:
        ctx = _load_macro_context(fund_code)

    fund_name = ctx.info.get("name", fund_code) if ctx else fund_code
    categories = _infer_categories(fund_name, portfolio_funds)

    if ak is None:
        payload = {
            "updated_at": datetime.now().isoformat(timespec="seconds"),
            "outlook": {
                "summary": t("macro_offline_summary", lang),
                "bias": "neutral",
                "horizon": t("macro_horizon", lang),
                "drivers": [t("news_offline", lang)],
            },
            "recent_releases": [],
            "upcoming_watch": [],
            "headlines": [],
            "holdings_watch": _holdings_watch(ctx, lang, categories),
            "fund_notes": _fund_notes(categories, lang),
            "categories": sorted(categories),
            "source_status": "offline",
        }
        set_cached("macro_intel", cache_key, payload)
        return payload

    all_recent, all_upcoming = _fetch_all_macro_rows(categories, lang)

    all_recent.sort(key=lambda x: x["date"], reverse=True)
    all_upcoming.sort(key=lambda x: x["date"])

    relevant_events = set()
    for cat in categories:
        relevant_events.update(CATEGORY_EVENTS.get(cat, []))

    filtered_upcoming = [
        u for u in all_upcoming
        if u["event_key"] in relevant_events or u.get("importance") == "high"
    ]
    if len(filtered_upcoming) < 4:
        existing = {u["event_key"] for u in filtered_upcoming}
        for item in _build_scheduled_watch(categories, lang):
            if item["event_key"] not in existing:
                filtered_upcoming.append(item)
                existing.add(item["event_key"])
    cal_events = calendar_events_for_watch(categories, lang)
    seen = {(u.get("event_key"), u.get("date"), u.get("ticker")) for u in filtered_upcoming}
    for item in cal_events:
        key = (item.get("event_key"), item.get("date"), item.get("ticker"))
        if key not in seen:
            filtered_upcoming.append(item)
            seen.add(key)
    filtered_upcoming = _dedupe_upcoming(filtered_upcoming)[:12]

    outlook = _build_outlook(all_recent, categories, lang)

    payload = {
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "outlook": outlook,
        "recent_releases": all_recent[:10],
        "upcoming_watch": filtered_upcoming,
        "headlines": _fetch_headlines(lang),
        "holdings_watch": _holdings_watch(ctx, lang, categories),
        "fund_notes": _fund_notes(categories, lang),
        "categories": sorted(categories),
        "source_status": "live",
    }
    set_cached("macro_intel", cache_key, payload)
    return payload
