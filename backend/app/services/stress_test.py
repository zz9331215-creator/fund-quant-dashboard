"""Historical stress test simulator."""

from __future__ import annotations

import numpy as np

from app.i18n import t
from app.services.fund_context import FundContext, load_fund_context

SCENARIO_KEYS = {
    "liquidity_crush": {"label_key": "stress_liquidity", "shock": -0.18, "recovery_days": 120},
    "us_drawdown_20": {"label_key": "stress_us20", "shock": -0.20, "recovery_days": 180},
    "chip_crash": {"label_key": "stress_chip", "shock": -0.35, "recovery_days": 365},
}


def get_scenarios(lang: str = "zh") -> dict:
    return {
        key: {
            "label": t(cfg["label_key"], lang),
            "shock": cfg["shock"],
            "recovery_days": cfg["recovery_days"],
        }
        for key, cfg in SCENARIO_KEYS.items()
    }


def run_stress_test(
    fund_codes: list[str],
    scenario: str = "liquidity_crush",
    lang: str = "zh",
    contexts: dict[str, FundContext] | None = None,
) -> dict:
    scenarios = get_scenarios(lang)
    cfg = scenarios.get(scenario, scenarios["liquidity_crush"])
    results = []

    for code in fund_codes:
        ctx = (contexts or {}).get(code) or load_fund_context(code)
        nav = ctx.nav["nav"]
        max_hist_dd = float(((nav / nav.cummax()) - 1).min())
        simulated_dd = min(cfg["shock"], max_hist_dd * 1.1)
        results.append(
            {
                "fund_code": ctx.code,
                "fund_name": ctx.info["name"],
                "scenario": cfg["label"],
                "simulated_loss_pct": round(simulated_dd * 100, 1),
                "historical_max_drawdown_pct": round(max_hist_dd * 100, 1),
                "estimated_recovery_days": cfg["recovery_days"],
            }
        )

    avg_loss = float(np.mean([r["simulated_loss_pct"] for r in results]))
    return {
        "scenario_key": scenario,
        "scenario_label": cfg["label"],
        "portfolio_avg_loss_pct": round(avg_loss, 1),
        "funds": results,
        "disclaimer": t("stress_disclaimer", lang),
    }
