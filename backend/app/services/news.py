"""Macro news catalyst tagging."""

from __future__ import annotations

from app.constants.akshare_cols import COL_BOARD_NAME, COL_US_BOND_10Y, SYMBOL_NORTHBOUND
from app.i18n import t
from app.models.schemas import GaugeMetric

try:
    import akshare as ak
except ImportError:
    ak = None


def _fetch_macro_signals(lang: str) -> list[dict]:
    signals = []
    if ak is None:
        return [
            {
                "tag": t("news_liquidity_watch", lang),
                "impact": "neutral",
                "text": t("news_offline", lang),
            },
        ]

    try:
        us = ak.bond_zh_us_rate()
        if us is not None and len(us) > 1:
            latest = us.iloc[-1]
            us10 = float(latest.get(COL_US_BOND_10Y, 4.2))
            if us10 >= 4.5:
                signals.append(
                    {
                        "tag": t("news_tightening", lang),
                        "impact": "bearish_growth",
                        "text": t("news_us10_high", lang, rate=us10),
                    }
                )
            else:
                signals.append(
                    {
                        "tag": t("news_easing", lang),
                        "impact": "bullish_growth",
                        "text": t("news_us10_low", lang, rate=us10),
                    }
                )
    except Exception:
        pass

    try:
        north = ak.stock_hsgt_north_net_flow_in_em(symbol=SYMBOL_NORTHBOUND)
        if north is not None and len(north) > 5:
            recent = north.tail(5)["value"].astype(float).sum()
            if recent > 0:
                signals.append(
                    {
                        "tag": t("news_north_in", lang),
                        "impact": "bullish_ashare",
                        "text": t("news_north_in_flow", lang, amount=recent / 1e8),
                    }
                )
            else:
                signals.append(
                    {
                        "tag": t("news_north_out", lang),
                        "impact": "bearish_ashare",
                        "text": t("news_north_out_flow", lang, amount=abs(recent) / 1e8),
                    }
                )
    except Exception:
        pass

    if not signals:
        signals.append(
            {
                "tag": t("news_calm", lang),
                "impact": "neutral",
                "text": t("news_no_event", lang),
            }
        )
    return signals


def analyze_news(fund_code: str, lang: str = "zh") -> tuple[GaugeMetric, float, list[str], dict]:
    signals = _fetch_macro_signals(lang)
    score = 50.0
    for s in signals:
        if s["impact"] in ("bullish_growth", "bullish_ashare"):
            score += 12
        elif s["impact"] in ("bearish_growth", "bearish_ashare"):
            score -= 12

    score = max(0, min(100, score))
    banner = [s["text"] for s in signals]

    if score >= 65:
        level, desc_key = "high", "news_positive"
    elif score >= 40:
        level, desc_key = "medium", "news_neutral"
    else:
        level, desc_key = "low", "news_negative"

    gauge = GaugeMetric(
        label=t("gauge_news", lang),
        value=round(score, 1),
        unit=t("unit_score", lang),
        level=level,
        description=t(desc_key, lang),
    )
    return gauge, score, banner, {"signals": signals, "fund_code": fund_code}
