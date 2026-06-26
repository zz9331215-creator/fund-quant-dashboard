"""Valuation & mean-reversion analysis."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.i18n import t
from app.models.schemas import GaugeMetric
from app.services.fund_context import FundContext, load_fund_context


def _percentile_rank(series: pd.Series, current: float) -> float:
    if series.empty:
        return 50.0
    return float((series <= current).mean() * 100)


def analyze_valuation(
    fund_code: str,
    lang: str = "zh",
    ctx: FundContext | None = None,
) -> tuple[GaugeMetric, float, dict]:
    ctx = ctx or load_fund_context(fund_code)
    nav = ctx.nav["nav"]
    current = float(nav.iloc[-1])

    pe_proxy = nav / nav.rolling(250, min_periods=60).mean()
    pe_proxy = pe_proxy.dropna()
    percentile = _percentile_rank(pe_proxy, float(pe_proxy.iloc[-1]))

    holdings = ctx.holdings
    avg_weight = float(holdings["weight"].mean()) if not holdings.empty else 5.0
    concentration_adj = min(10, avg_weight * 0.3)
    percentile = min(99, percentile + concentration_adj)

    if percentile <= 20:
        level, desc_key = "low", "val_low"
    elif percentile <= 50:
        level, desc_key = "medium", "val_medium"
    elif percentile <= 80:
        level, desc_key = "high", "val_high"
    else:
        level, desc_key = "extreme", "val_extreme"

    mean_reversion_prob = max(5, min(95, abs(percentile - 50) * 1.6))
    score = max(0, min(100, 100 - percentile))
    desc = t(desc_key, lang)
    reversion = t("val_reversion", lang, prob=mean_reversion_prob)

    gauge = GaugeMetric(
        label=t("gauge_valuation", lang),
        value=round(percentile, 1),
        unit="%",
        level=level,
        description=f"{desc}. {reversion}",
    )
    details = {
        "nav_percentile": round(percentile, 1),
        "mean_reversion_probability": round(mean_reversion_prob, 1),
        "current_nav": round(current, 4),
        "pe_proxy": round(float(pe_proxy.iloc[-1]), 3),
    }
    return gauge, score, details
