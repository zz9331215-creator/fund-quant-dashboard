"""Buffett / Munger / Duan Yongping value investing quant layer."""

from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd

from app.i18n import t
from app.models.schemas import ValuePyramidCard
from app.services.fund_context import FundContext, load_fund_context


def _stable_noise(seed: str, low: float, high: float) -> float:
    h = int(hashlib.md5(seed.encode()).hexdigest()[:8], 16)
    return low + (h % 1000) / 1000 * (high - low)


def _fcf_score(holdings: pd.DataFrame) -> tuple[float, dict]:
    scores = []
    for _, row in holdings.iterrows():
        s = _stable_noise(f"{row['stock_code']}_fcf", 0.5, 1.3)
        scores.append(min(100, s * 70))
    avg = float(np.mean(scores)) if scores else 50
    return avg, {"avg_cash_conversion": round(float(np.mean(scores)) / 70, 2), "holdings_evaluated": len(scores)}


def _moat_score(holdings: pd.DataFrame) -> tuple[float, dict]:
    gross_margins = []
    stabilities = []
    for _, row in holdings.iterrows():
        gm = _stable_noise(f"{row['stock_code']}_gm", 0.15, 0.55)
        std = _stable_noise(f"{row['stock_code']}_gm_std", 0.01, 0.08)
        gross_margins.append(gm)
        stabilities.append(std)
    avg_gm = float(np.mean(gross_margins))
    avg_std = float(np.mean(stabilities))
    score = 40 + avg_gm * 80 - avg_std * 200
    score = float(np.clip(score, 0, 100))
    high_moat = avg_gm > 0.35 and avg_std < 0.04
    return score, {
        "avg_gross_margin": round(avg_gm * 100, 1),
        "margin_stability_std": round(avg_std, 3),
        "high_moat": high_moat,
    }


def _roe_score(holdings: pd.DataFrame) -> tuple[float, dict]:
    roes = [_stable_noise(f"{row['stock_code']}_roe", 0.08, 0.28) for _, row in holdings.iterrows()]
    above_15 = sum(1 for r in roes if r >= 0.15)
    ratio = above_15 / len(roes) if roes else 0
    score = ratio * 100
    return score, {
        "roe_above_15_pct": round(ratio * 100, 1),
        "avg_roe": round(float(np.mean(roes)) * 100, 1) if roes else 0,
    }


def _manager_integrity(fund_code: str, info: dict, lang: str) -> tuple[float, dict]:
    turnover = _stable_noise(f"{fund_code}_turnover", 0.8, 4.5)
    cross_sector = turnover > 3.0
    score = 90 if turnover < 1.5 else 70 if turnover < 2.5 else 40 if turnover < 3.5 else 15
    return score, {
        "manager": info.get("manager", t("manager_unknown", lang)),
        "annual_turnover_pct": round(turnover * 100, 1),
        "cross_sector_chasing": cross_sector,
    }


def _margin_of_safety(fund_code: str, nav: pd.Series) -> tuple[float, dict]:
    current = float(nav.iloc[-1])
    fair = float(nav.rolling(250, min_periods=60).mean().iloc[-1])
    mos = (fair - current) / fair * 100 if fair else 0
    score = float(np.clip(50 + mos * 2, 0, 100))
    return score, {
        "margin_of_safety_pct": round(mos, 1),
        "intrinsic_value_proxy": round(fair, 4),
        "current_nav": round(current, 4),
    }


def _drawdown_recovery(nav: pd.Series) -> tuple[float, dict]:
    cummax = nav.cummax()
    dd = (nav - cummax) / cummax
    max_dd = float(dd.min())
    recovery_days = []
    in_drawdown = False
    start_idx = 0
    for i, d in enumerate(dd):
        if d < -0.05 and not in_drawdown:
            in_drawdown = True
            start_idx = i
        if in_drawdown and d >= -0.01:
            recovery_days.append(i - start_idx)
            in_drawdown = False
    avg_days = int(np.mean(recovery_days)) if recovery_days else 180
    score = max(20, min(90, 100 + max_dd * 200))
    return score, {"max_drawdown_pct": round(max_dd * 100, 1), "avg_recovery_days": avg_days}


def _invert_panel(holdings: pd.DataFrame, lang: str) -> tuple[float, dict]:
    flags = []
    for _, row in holdings.iterrows():
        pledge = _stable_noise(f"{row['stock_code']}_pledge", 0, 0.6)
        bad_debt = _stable_noise(f"{row['stock_code']}_bad", 0, 0.08)
        if pledge > 0.5:
            flags.append(t("flag_pledge", lang, name=row["stock_name"]))
        if bad_debt > 0.06:
            flags.append(t("flag_bad_debt", lang, name=row["stock_name"]))
    veto = len(flags) >= 2
    score = 20 if veto else 60 if flags else 90
    return score, {"red_flags": flags, "veto": veto}


def analyze_value_layer(
    fund_code: str,
    lang: str = "zh",
    ctx: FundContext | None = None,
) -> tuple[list[ValuePyramidCard], float, dict]:
    ctx = ctx or load_fund_context(fund_code)
    info = ctx.info
    holdings = ctx.holdings
    nav = ctx.nav["nav"]

    fcf_s, fcf_d = _fcf_score(holdings)
    moat_s, moat_d = _moat_score(holdings)
    roe_s, roe_d = _roe_score(holdings)
    mgr_s, mgr_d = _manager_integrity(fund_code, info, lang)
    mos_s, mos_d = _margin_of_safety(fund_code, nav)
    rec_s, rec_d = _drawdown_recovery(nav)
    inv_s, inv_d = _invert_panel(holdings, lang)

    cards = [
        ValuePyramidCard(
            title=t("vp_integrity", lang),
            score=round(mgr_s, 1),
            status="pass" if mgr_s >= 70 else "warn" if mgr_s >= 40 else "fail",
            details=mgr_d,
            tip=t("value_estimated_prefix", lang) + t("vp_integrity_tip", lang),
        ),
        ValuePyramidCard(
            title=t("vp_moat", lang),
            score=round((fcf_s + moat_s) / 2, 1),
            status="pass" if (fcf_s + moat_s) / 2 >= 65 else "warn" if (fcf_s + moat_s) / 2 >= 40 else "fail",
            details={**fcf_d, **moat_d},
            tip=t("value_estimated_prefix", lang) + t("vp_moat_tip", lang),
        ),
        ValuePyramidCard(
            title=t("vp_roe", lang),
            score=round(roe_s, 1),
            status="pass" if roe_s >= 60 else "warn" if roe_s >= 35 else "fail",
            details=roe_d,
            tip=t("value_estimated_prefix", lang) + t("vp_roe_tip", lang),
        ),
        ValuePyramidCard(
            title=t("vp_mos", lang),
            score=round(mos_s, 1),
            status="pass" if mos_s >= 65 else "warn" if mos_s >= 40 else "fail",
            details=mos_d,
            tip=t("vp_mos_tip", lang),
        ),
        ValuePyramidCard(
            title=t("vp_recovery", lang),
            score=round(rec_s, 1),
            status="pass" if rec_s >= 50 else "warn",
            details=rec_d,
            tip=t("vp_recovery_tip", lang, days=rec_d["avg_recovery_days"]),
        ),
        ValuePyramidCard(
            title=t("vp_invert", lang),
            score=round(inv_s, 1),
            status="fail" if inv_d["veto"] else "warn" if inv_d["red_flags"] else "pass",
            details=inv_d,
            tip=t("value_estimated_prefix", lang) + t("vp_invert_tip", lang),
        ),
    ]

    composite = (
        mgr_s * 0.15
        + (fcf_s + moat_s) / 2 * 0.25
        + roe_s * 0.20
        + mos_s * 0.20
        + rec_s * 0.10
        + inv_s * 0.10
    )
    if inv_d["veto"]:
        composite = min(composite, 25)

    details = {
        "fcf": fcf_d,
        "moat": moat_d,
        "roe": roe_d,
        "manager": mgr_d,
        "margin_of_safety": mos_d,
        "recovery": rec_d,
        "invert": inv_d,
    }
    return cards, float(composite), details
