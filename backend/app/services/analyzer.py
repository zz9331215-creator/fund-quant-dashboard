"""Main analysis orchestrator."""

from __future__ import annotations

from app.config import WEIGHTS
from app.data.holdings_store import holdings_by_code, merge_holdings_override
from app.i18n import normalize_lang, t
from app.models.schemas import FundAnalysisResponse
from app.services.fund_context import build_data_quality, load_fund_context
from app.services.news import analyze_news
from app.services.portfolio import analyze_portfolio_overlap
from app.services.sentiment import analyze_sentiment
from app.services.strategy import generate_action_guide
from app.services.stress_test import run_stress_test
from app.services.trend import analyze_trend
from app.services.valuation import analyze_valuation
from app.services.value_investing import analyze_value_layer
from app.services.macro_intel import get_macro_intel_if_cached
from app.services.position_metrics import build_position_metrics
from app.data.portfolio_presets import MAX_OVERLAP_FUNDS


def _alpha_level(score: float, lang: str) -> str:
    if score >= 75:
        return t("alpha_strong_buy", lang)
    if score >= 60:
        return t("alpha_active_dca", lang)
    if score >= 45:
        return t("alpha_watch", lang)
    if score >= 30:
        return t("alpha_caution", lang)
    return t("alpha_pause", lang)


def analyze_fund(
    fund_code: str,
    portfolio_codes: list[str] | None = None,
    lang: str = "zh",
    holdings_override: list[dict] | None = None,
) -> FundAnalysisResponse:
    lang = normalize_lang(lang)
    holdings_list = merge_holdings_override(holdings_override)
    holdings_map = holdings_by_code(holdings_list)
    ctx = load_fund_context(fund_code)
    info = ctx.info

    val_gauge, val_score, val_details = analyze_valuation(fund_code, lang, ctx)
    trend_gauge, trend_score, trend_details = analyze_trend(fund_code, lang, ctx)
    sent_gauge, sent_score, _ = analyze_sentiment(fund_code, lang, ctx)
    news_gauge, news_score, banner, _ = analyze_news(fund_code, lang)
    value_cards, value_score, value_details = analyze_value_layer(fund_code, lang, ctx)

    risk_score = value_details["invert"]["veto"] and 10 or (
        100 - abs(value_details["recovery"]["max_drawdown_pct"])
    )
    risk_score = max(0, min(100, risk_score))

    raw_scores = {
        "value": value_score,
        "valuation": val_score,
        "trend": trend_score,
        "sentiment": sent_score,
        "news": news_score,
        "risk": risk_score,
    }

    alpha = sum(raw_scores[k] * WEIGHTS[k] for k in WEIGHTS)
    if value_details["invert"]["veto"]:
        alpha = min(alpha, 30)

    crowding = trend_details.get("crowding_gauge", {})
    action = generate_action_guide(
        fund_name=info["name"],
        alpha_score=alpha,
        value_score=value_score,
        valuation_pct=val_details["nav_percentile"],
        sentiment_temp=sent_gauge.value,
        trend_score=trend_score,
        crowding_level=crowding.get("level", "medium"),
        veto=value_details["invert"]["veto"],
        lang=lang,
    )

    overlap = None
    extra = [c for c in (portfolio_codes or []) if c != fund_code]
    if extra:
        try:
            overlap_codes = [fund_code] + extra[: MAX_OVERLAP_FUNDS - 1]
            overlap = analyze_portfolio_overlap(overlap_codes, lang)
            if len(extra) > MAX_OVERLAP_FUNDS - 1:
                overlap["truncated"] = True
                overlap["truncated_note"] = t("overlap_truncated", lang, max=MAX_OVERLAP_FUNDS)
        except Exception:
            overlap = {"warnings": [t("overlap_load_failed", lang, count=1)], "codes": [fund_code]}

    stress_codes = [fund_code] + extra[: MAX_OVERLAP_FUNDS - 1]
    stress_ctx = {ctx.code: ctx}
    for c in stress_codes[1:]:
        try:
            stress_ctx[c] = load_fund_context(c)
        except Exception:
            pass
    stress = run_stress_test(stress_codes, "liquidity_crush", lang, stress_ctx)
    position_metrics = build_position_metrics(ctx, lang, holdings_map)
    data_quality = build_data_quality(ctx, lang)
    macro_intel = get_macro_intel_if_cached(fund_code, lang, holdings_list)

    return FundAnalysisResponse(
        fund_code=info["code"],
        fund_name=info["name"],
        alpha_score=round(alpha, 1),
        alpha_level=_alpha_level(alpha, lang),
        gauges={
            "valuation": val_gauge,
            "sentiment": sent_gauge,
            "trend": trend_gauge,
            "news": news_gauge,
        },
        value_pyramid=value_cards,
        action_guide=action,
        stress_test=stress,
        portfolio_overlap=overlap,
        macro_banner=banner,
        macro_intel=macro_intel,
        raw_scores={k: round(v, 1) for k, v in raw_scores.items()},
        position_metrics=position_metrics,
        data_quality=data_quality,
        lang=lang,
    )
