"""Fund data fetching with AkShare, cache, and graceful fallbacks."""

from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from typing import Any

import pandas as pd

from app.constants import akshare_cols as cols

try:
    import akshare as ak
except ImportError:
    ak = None

_executor = ThreadPoolExecutor(max_workers=6)
_FUND_NAME_DF: pd.DataFrame | None = None
_AK_TIMEOUT = 15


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


def get_fund_basic_info(fund_code: str) -> dict[str, Any]:
    code = normalize_fund_code(fund_code)
    info: dict[str, Any] = {"code": code, "name": f"{cols.FALLBACK_FUND_PREFIX}{code}"}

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
        return info

    df = _get_fund_name_df()
    if df is not None and not df.empty:
        col_code = next((c for c in df.columns if cols.col_has_code(c)), None)
        col_name = next((c for c in df.columns if cols.col_has_short_name(c)), None)
        if col_code and col_name:
            row = df[df[col_code].astype(str).str.zfill(6) == code]
            if not row.empty:
                info["name"] = str(row.iloc[0][col_name])
    return info


def get_fund_nav_history(fund_code: str, days: int = 250) -> pd.DataFrame:
    code = normalize_fund_code(fund_code)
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

    if df is None or df.empty:
        return _fallback_nav(code, days)

    try:
        date_col = next((c for c in df.columns if cols.col_has_nav_date(c)), df.columns[0])
        nav_col = next((c for c in df.columns if cols.col_has_unit_nav(c)), df.columns[-1])
        out = df[[date_col, nav_col]].copy()
        out.columns = ["date", "nav"]
        out["date"] = pd.to_datetime(out["date"])
        out["nav"] = pd.to_numeric(out["nav"], errors="coerce")
        out = out.dropna().sort_values("date").tail(days)
        if out.empty:
            return _fallback_nav(code, days)
        return out.reset_index(drop=True)
    except Exception:
        return _fallback_nav(code, days)


def get_fund_holdings(fund_code: str) -> pd.DataFrame:
    code = normalize_fund_code(fund_code)
    df = _safe_call(ak.fund_portfolio_hold_em, symbol=code, date="2024", timeout=12)
    if df is None or df.empty:
        df = _safe_call(ak.fund_portfolio_hold_em, symbol=code, date="2023", timeout=12)
    if df is None or df.empty:
        return pd.DataFrame(
            {
                "stock_code": [x[0] for x in cols.FALLBACK_STOCKS],
                "stock_name": [x[1] for x in cols.FALLBACK_STOCKS],
                "weight": [9.5, 8.2, 7.1, 6.8, 5.5],
            }
        )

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
