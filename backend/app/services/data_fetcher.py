"""Fund data fetching with AkShare, disk cache, and graceful fallbacks."""

from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from datetime import datetime
from typing import Any

import pandas as pd

from app.constants import akshare_cols as cols
from app.services.disk_cache import get_cached, set_cached

try:
    import akshare as ak
except ImportError:
    ak = None

_executor = ThreadPoolExecutor(max_workers=6)
_FUND_NAME_DF: pd.DataFrame | None = None
_AK_TIMEOUT = 15
NAV_CACHE_TTL = 3600
HOLDINGS_CACHE_TTL = 86400
MOCK_DISK_TTL = 300

QDII_KEYWORDS = (
    "QDII", "qdii", "Nasdaq", "S&P", "NYSE",
    "\u7eb3\u65af\u8fbe\u514b", "\u6807\u666e", "\u7f8e\u80a1", "\u6052\u751f\u79d1\u6280",
    "\u6b27\u6d32", "\u65e5\u7ecf", "\u9053\u743c",
)


def is_qdii_fund(info: dict[str, Any] | None) -> bool:
    if not info:
        return False
    text = f"{info.get('name', '')} {info.get('type', '')}"
    return any(k in text for k in QDII_KEYWORDS)


def _qdii_holdings_proxy() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "stock_code": ["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "META", "TSLA"],
            "stock_name": ["Apple", "Microsoft", "NVIDIA", "Alphabet", "Amazon", "Meta", "Tesla"],
            "weight": [12.0, 11.0, 10.5, 9.0, 8.5, 7.5, 6.0],
        }
    )


def _safe_call(fn, *args, timeout: int = _AK_TIMEOUT, **kwargs):
    if ak is None or fn is None:
        return None
    try:
        future = _executor.submit(fn, *args, **kwargs)
        return future.result(timeout=timeout)
    except (FuturesTimeout, Exception):
        return None


def _fallback_nav(code: str, days: int) -> pd.DataFrame:
    dates = pd.date_range(end=pd.Timestamp.today(), periods=days, freq="B")
    import numpy as np

    rng = np.random.default_rng(abs(hash(code)) % (2**32))
    nav = 1.0 + np.cumsum(rng.normal(0.0005, 0.012, len(dates)))
    return pd.DataFrame({"date": dates, "nav": nav})


def normalize_fund_code(code: str) -> str:
    return re.sub(r"\D", "", code).zfill(6)[-6:]


def _get_fund_name_df() -> pd.DataFrame | None:
    global _FUND_NAME_DF
    if _FUND_NAME_DF is None:
        _FUND_NAME_DF = _safe_call(ak.fund_name_em, timeout=25)
    return _FUND_NAME_DF


def _parse_nav_df(df: pd.DataFrame, days: int) -> pd.DataFrame | None:
    try:
        date_col = next((c for c in df.columns if cols.col_has_nav_date(c)), df.columns[0])
        nav_col = next((c for c in df.columns if cols.col_has_unit_nav(c)), df.columns[-1])
        out = df[[date_col, nav_col]].copy()
        out.columns = ["date", "nav"]
        out["date"] = pd.to_datetime(out["date"])
        out["nav"] = pd.to_numeric(out["nav"], errors="coerce")
        out = out.dropna().sort_values("date").tail(days)
        return out.reset_index(drop=True) if not out.empty else None
    except Exception:
        return None


def get_fund_basic_info(fund_code: str) -> tuple[dict[str, Any], str]:
    code = normalize_fund_code(fund_code)
    info: dict[str, Any] = {"code": code, "name": f"{cols.FALLBACK_FUND_PREFIX}{code}"}
    source = "fallback"

    detail = _safe_call(ak.fund_individual_basic_info_xq, symbol=code, timeout=10)
    if detail is not None and not detail.empty:
        mapping = dict(zip(detail.iloc[:, 0], detail.iloc[:, 1]))
        info.update(
            {
                "name": mapping.get(cols.KEY_FUND_NAME, info["name"]),
                "type": mapping.get(cols.KEY_FUND_TYPE, ""),
                "manager": mapping.get(cols.KEY_MANAGER, ""),
                "company": mapping.get(cols.KEY_COMPANY, ""),
                "scale": mapping.get(cols.KEY_SCALE, ""),
            }
        )
        return info, "live"

    df = _get_fund_name_df()
    if df is not None and not df.empty:
        col_code = next((c for c in df.columns if cols.col_has_code(c)), None)
        col_name = next((c for c in df.columns if cols.col_has_short_name(c)), None)
        if col_code and col_name:
            row = df[df[col_code].astype(str).str.zfill(6) == code]
            if not row.empty:
                info["name"] = str(row.iloc[0][col_name])
                return info, "live"
    return info, source


def get_fund_nav_history(fund_code: str, days: int = 250) -> pd.DataFrame:
    df, _ = get_fund_nav_history_with_meta(fund_code, days)
    return df


def get_fund_nav_history_with_meta(fund_code: str, days: int = 250) -> tuple[pd.DataFrame, dict[str, Any]]:
    code = normalize_fund_code(fund_code)
    cache_key = f"{code}_{days}"
    cached = get_cached("nav", cache_key, NAV_CACHE_TTL)
    if cached:
        df = pd.DataFrame(cached)
        df["date"] = pd.to_datetime(df["date"])
        return df, {"nav_source": "live", "nav_cached": True}

    df = None
    if ak is not None:
        df = _safe_call(
            ak.fund_open_fund_info_em,
            symbol=code,
            indicator=cols.INDICATOR_NAV_TREND,
            timeout=12,
        )
        if (df is None or df.empty) and hasattr(ak, "fund_em_open_fund_info"):
            df = _safe_call(
                ak.fund_em_open_fund_info,
                fund=code,
                indicator=cols.INDICATOR_NAV_TREND,
                timeout=12,
            )

    if df is not None and not df.empty:
        out = _parse_nav_df(df, days)
        if out is not None:
            set_cached("nav", cache_key, out.assign(date=out["date"].astype(str)).to_dict(orient="list"))
            return out, {"nav_source": "live", "nav_cached": False}

    mock = _fallback_nav(code, days)
    return mock, {"nav_source": "mock", "nav_cached": False}


def get_fund_holdings(fund_code: str, fund_info: dict[str, Any] | None = None) -> pd.DataFrame:
    df, _ = get_fund_holdings_with_meta(fund_code, fund_info)
    return df


def get_fund_holdings_with_meta(
    fund_code: str,
    fund_info: dict[str, Any] | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    code = normalize_fund_code(fund_code)
    cached = get_cached("holdings", code, HOLDINGS_CACHE_TTL)
    if cached:
        meta = cached.get("meta", {})
        meta["holdings_cached"] = True
        return pd.DataFrame(cached["rows"]), meta

    current_year = datetime.now().year
    for year in (str(current_year), str(current_year - 1), str(current_year - 2)):
        df = _safe_call(ak.fund_portfolio_hold_em, symbol=code, date=year, timeout=12)
        if df is not None and not df.empty:
            parsed = _parse_holdings_df(df)
            if parsed is not None:
                set_cached(
                    "holdings",
                    code,
                    {"rows": parsed.to_dict(orient="list"), "meta": {"holdings_source": "live", "holdings_year": year}},
                )
                return parsed, {"holdings_source": "live", "holdings_year": year, "holdings_cached": False}

    if is_qdii_fund(fund_info):
        proxy = _qdii_holdings_proxy()
        return proxy, {
            "holdings_source": "qdii_proxy",
            "holdings_year": None,
            "holdings_cached": False,
        }

    fallback = pd.DataFrame(
        {
            "stock_code": [x[0] for x in cols.FALLBACK_STOCKS],
            "stock_name": [x[1] for x in cols.FALLBACK_STOCKS],
            "weight": [9.5, 8.2, 7.1, 6.8, 5.5],
        }
    )
    return fallback, {"holdings_source": "mock", "holdings_year": None, "holdings_cached": False}


def _parse_holdings_df(df: pd.DataFrame) -> pd.DataFrame | None:
    try:
        code_col = next((c for c in df.columns if cols.col_has_stock_code(c)), df.columns[1])
        name_col = next((c for c in df.columns if cols.col_has_stock_name(c)), df.columns[2])
        weight_col = next((c for c in df.columns if cols.col_has_weight(c)), df.columns[-1])
        out = df[[code_col, name_col, weight_col]].head(10).copy()
        out.columns = ["stock_code", "stock_name", "weight"]
        out["weight"] = (
            out["weight"]
            .astype(str)
            .str.replace("%", "", regex=False)
            .pipe(pd.to_numeric, errors="coerce")
            .fillna(0)
        )
        return out.reset_index(drop=True)
    except Exception:
        return None
