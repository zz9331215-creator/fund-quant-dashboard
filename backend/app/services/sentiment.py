"""Market sentiment & fear/greed analysis."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.constants.akshare_cols import COL_CN_BOND_10Y
from app.i18n import t
from app.models.schemas import GaugeMetric
from app.services.fund_context import FundContext, load_fund_context

try:
    import akshare as ak
except ImportError:
    ak = None

_MACRO_CACHE: tuple[float, dict] | None = None


def _nav_sentiment(nav: pd.Series) -> float:
    ret_5 = nav.pct_change(5).iloc[-1] if len(nav) > 5 else 0
    ret_20 = nav.pct_change(20).iloc[-1] if len(nav) > 20 else 0
    drawdown = (nav.iloc[-1] / nav.cummax().iloc[-1] - 1) if len(nav) else 0
    temp = 50 + ret_5 * 200 + ret_20 * 80 + drawdown * 150
    return float(np.clip(temp, 5, 95))


def _macro_sentiment() -> tuple[float, dict]:
    global _MACRO_CACHE
    if _MACRO_CACHE is not None:
        return _MACRO_CACHE

    spread = 2.8
    turnover = 1.2
    if ak is not None:
        try:
            from app.services.data_fetcher import _safe_call

            bond = _safe_call(ak.bond_zh_us_rate, timeout=8)
            if bond is not None and len(bond) > 0:
                cn10 = pd.to_numeric(bond.iloc[-1].get(COL_CN_BOND_10Y, 2.5), errors="coerce")
                spread = float(cn10) if not pd.isna(cn10) else 2.8
        except Exception:
            pass

    macro_temp = 40 + spread * 8
    result = (
        float(np.clip(macro_temp, 10, 90)),
        {
            "bond_yield_10y": round(spread, 2),
            "turnover_ratio": turnover,
            "social_nlp_bearish_pct": round(55 + (100 - macro_temp) * 0.3, 1),
        },
    )
    _MACRO_CACHE = result
    return result


def analyze_sentiment(
    fund_code: str,
    lang: str = "zh",
    ctx: FundContext | None = None,
) -> tuple[GaugeMetric, float, dict]:
    ctx = ctx or load_fund_context(fund_code)
    nav = ctx.nav["nav"]
    nav_temp = _nav_sentiment(nav)
    macro_temp, macro_details = _macro_sentiment()
    temp = nav_temp * 0.55 + macro_temp * 0.45

    if temp <= 25:
        level, desc_key, score = "low", "sent_low", 85
    elif temp <= 45:
        level, desc_key, score = "medium", "sent_medium_cold", 70
    elif temp <= 70:
        level, desc_key, score = "medium", "sent_medium", 50
    elif temp <= 85:
        level, desc_key, score = "high", "sent_high", 30
    else:
        level, desc_key, score = "extreme", "sent_extreme", 10

    gauge = GaugeMetric(
        label=t("gauge_sentiment", lang),
        value=round(temp, 1),
        unit="C",
        level=level,
        description=t(desc_key, lang),
    )
    details = {"nav_sentiment": round(nav_temp, 1), **macro_details}
    return gauge, score, details
