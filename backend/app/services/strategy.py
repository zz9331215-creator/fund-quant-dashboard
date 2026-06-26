"""DCA / position action guide generator."""

from __future__ import annotations

from app.i18n import t
from app.models.schemas import ActionGuide


def _crowd_label(level: str, lang: str) -> str:
    return t(f"level_{level}", lang)


def generate_action_guide(
    fund_name: str,
    alpha_score: float,
    value_score: float,
    valuation_pct: float,
    sentiment_temp: float,
    trend_score: float,
    crowding_level: str,
    veto: bool,
    lang: str = "zh",
) -> ActionGuide:
    if veto:
        return ActionGuide(
            scenario=t("act_veto_scenario", lang),
            conclusion=t("act_veto_conclusion", lang, name=fund_name),
            action=t("act_veto_action", lang),
            action_code="REDUCE",
            confidence=0.92,
        )

    if value_score >= 70 and valuation_pct <= 25 and sentiment_temp <= 30:
        return ActionGuide(
            scenario=t("act_fear_scenario", lang),
            conclusion=t(
                "act_fear_conclusion",
                lang,
                name=fund_name,
                value=value_score,
                val=valuation_pct,
                temp=sentiment_temp,
            ),
            action=t("act_fear_action", lang),
            action_code="BUY_3X",
            confidence=0.88,
        )

    if valuation_pct >= 85 or crowding_level == "extreme":
        return ActionGuide(
            scenario=t("act_bubble_scenario", lang),
            conclusion=t(
                "act_bubble_conclusion",
                lang,
                name=fund_name,
                val=valuation_pct,
                crowd=_crowd_label(crowding_level, lang),
            ),
            action=t("act_bubble_action", lang),
            action_code="ROTATE",
            confidence=0.85,
        )

    if trend_score >= 65 and value_score >= 55 and valuation_pct <= 60:
        return ActionGuide(
            scenario=t("act_confirm_scenario", lang),
            conclusion=t("act_confirm_conclusion", lang, name=fund_name),
            action=t("act_confirm_action", lang),
            action_code="HOLD",
            confidence=0.75,
        )

    if alpha_score >= 65:
        return ActionGuide(
            scenario=t("act_bullish_scenario", lang),
            conclusion=t("act_bullish_conclusion", lang, name=fund_name, alpha=alpha_score),
            action=t("act_bullish_action", lang),
            action_code="HOLD",
            confidence=0.68,
        )

    return ActionGuide(
        scenario=t("act_wait_scenario", lang),
        conclusion=t("act_wait_conclusion", lang, name=fund_name, alpha=alpha_score),
        action=t("act_wait_action", lang),
        action_code="PAUSE_DCA",
        confidence=0.60,
    )
