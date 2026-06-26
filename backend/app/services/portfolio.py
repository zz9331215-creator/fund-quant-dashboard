"""Portfolio overlap & similarity matrix."""

from __future__ import annotations

import pandas as pd

from app.i18n import t
from app.services.fund_context import load_fund_context


def _overlap_ratio(h1: pd.DataFrame, h2: pd.DataFrame) -> float:
    s1 = set(h1["stock_code"].astype(str).str.zfill(6))
    s2 = set(h2["stock_code"].astype(str).str.zfill(6))
    if not s1 or not s2:
        return 0.0
    return len(s1 & s2) / len(s1 | s2) * 100


def analyze_portfolio_overlap(fund_codes: list[str], lang: str = "zh") -> dict:
    codes = list(dict.fromkeys(fund_codes))
    contexts = {}
    failed: list[str] = []

    for c in codes:
        try:
            contexts[c] = load_fund_context(c)
        except Exception:
            failed.append(c)

    valid_codes = [c for c in codes if c in contexts]
    if len(valid_codes) < 2:
        return {
            "codes": valid_codes,
            "names": [contexts[c].info.get("name", c) for c in valid_codes],
            "similarity_matrix": [[100.0]] if valid_codes else [],
            "warnings": failed and [t("overlap_load_failed", lang, count=len(failed))] or [],
            "failed_codes": failed,
        }

    names = {c: contexts[c].info["name"] for c in valid_codes}
    matrix: list[list[float]] = []
    warnings: list[str] = []

    for i, ci in enumerate(valid_codes):
        row = []
        for j, cj in enumerate(valid_codes):
            if i == j:
                row.append(100.0)
            else:
                ratio = _overlap_ratio(contexts[ci].holdings, contexts[cj].holdings)
                row.append(round(ratio, 1))
                if i < j and ratio >= 60:
                    warnings.append(
                        t("overlap_warn", lang, a=names[ci], b=names[cj], ratio=ratio)
                    )
        matrix.append(row)

    if failed:
        warnings.insert(0, t("overlap_load_failed", lang, count=len(failed)))

    return {
        "codes": valid_codes,
        "names": [names[c] for c in valid_codes],
        "similarity_matrix": matrix,
        "warnings": warnings,
        "failed_codes": failed,
    }
