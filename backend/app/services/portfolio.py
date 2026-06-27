"""Portfolio overlap & similarity matrix with shared holding details."""

from __future__ import annotations

import pandas as pd

from app.i18n import t
from app.services.fund_context import load_fund_context


def _normalize_code(code: str) -> str:
    return str(code).strip().zfill(6)


def _holdings_map(h: pd.DataFrame) -> dict[str, dict]:
    result: dict[str, dict] = {}
    if h is None or h.empty:
        return result
    for _, row in h.iterrows():
        code = str(row["stock_code"]).strip()
        if code.isdigit():
            code = code.zfill(6)
        name = str(row.get("stock_name") or code).strip()
        weight = float(row.get("weight") or 0)
        result[code] = {
            "stock_code": code,
            "stock_name": name,
            "weight": round(weight, 2),
        }
    return result


def _jaccard_overlap(h1: pd.DataFrame, h2: pd.DataFrame) -> float:
    s1 = set(_holdings_map(h1))
    s2 = set(_holdings_map(h2))
    if not s1 or not s2:
        return 0.0
    return len(s1 & s2) / len(s1 | s2) * 100


def _weighted_overlap(h1: pd.DataFrame, h2: pd.DataFrame) -> float:
    m1 = _holdings_map(h1)
    m2 = _holdings_map(h2)
    shared = set(m1) & set(m2)
    if not shared:
        return 0.0
    union = set(m1) | set(m2)
    numerator = sum(min(m1[c]["weight"], m2[c]["weight"]) for c in shared)
    denominator = sum(max(m1.get(c, {}).get("weight", 0), m2.get(c, {}).get("weight", 0)) for c in union)
    if denominator <= 0:
        return _jaccard_overlap(h1, h2)
    return numerator / denominator * 100


def _overlap_ratio(h1: pd.DataFrame, h2: pd.DataFrame) -> float:
    return _weighted_overlap(h1, h2)


def _shared_stocks(h1: pd.DataFrame, h2: pd.DataFrame) -> list[dict]:
    m1 = _holdings_map(h1)
    m2 = _holdings_map(h2)
    shared: list[dict] = []
    for code in sorted(set(m1) & set(m2)):
        a, b = m1[code], m2[code]
        shared.append({
            "stock_code": code,
            "stock_name": a["stock_name"] or b["stock_name"],
            "weight_a": a["weight"],
            "weight_b": b["weight"],
            "combined_weight": round(a["weight"] + b["weight"], 2),
        })
    shared.sort(key=lambda x: (-x["combined_weight"], x["stock_code"]))
    return shared


def _format_stock_list(stocks: list[dict], lang: str, limit: int = 5) -> str:
    if not stocks:
        return t("overlap_no_shared", lang)
    names = [s["stock_name"] for s in stocks[:limit]]
    text = "\u3001".join(names) if lang == "zh" else ", ".join(names)
    extra = len(stocks) - limit
    if extra > 0:
        text += t("overlap_more_stocks", lang, count=extra)
    return text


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
        warnings = []
        if failed:
            warnings.append(t("overlap_load_failed", lang, count=len(failed)))
        return {
            "codes": valid_codes,
            "names": [contexts[c].info.get("name", c) for c in valid_codes],
            "similarity_matrix": [[100.0]] if valid_codes else [],
            "overlap_pairs": [],
            "warnings": warnings,
            "failed_codes": failed,
            "error": "insufficient_funds" if len(valid_codes) < 2 else None,
        }

    names = {c: contexts[c].info["name"] for c in valid_codes}
    matrix: list[list[float]] = []
    warnings: list[str] = []
    overlap_pairs: list[dict] = []

    for i, ci in enumerate(valid_codes):
        row = []
        for j, cj in enumerate(valid_codes):
            if i == j:
                row.append(100.0)
            else:
                ratio = _overlap_ratio(contexts[ci].holdings, contexts[cj].holdings)
                row.append(round(ratio, 1))
        matrix.append(row)

    for i, ci in enumerate(valid_codes):
        for j, cj in enumerate(valid_codes):
            if i >= j:
                continue
            ratio = matrix[i][j]
            shared = _shared_stocks(contexts[ci].holdings, contexts[cj].holdings)
            pair = {
                "fund_a_code": ci,
                "fund_a_name": names[ci],
                "fund_b_code": cj,
                "fund_b_name": names[cj],
                "similarity_pct": ratio,
                "shared_stocks": shared,
                "shared_count": len(shared),
            }
            overlap_pairs.append(pair)

            if ratio >= 40 or len(shared) >= 2:
                stock_text = _format_stock_list(shared, lang)
                warnings.append(
                    t(
                        "overlap_warn_detail",
                        lang,
                        a=names[ci],
                        b=names[cj],
                        ratio=ratio,
                        count=len(shared),
                        stocks=stock_text,
                    )
                )
            elif ratio >= 25 and shared:
                warnings.append(
                    t(
                        "overlap_warn_mild",
                        lang,
                        a=names[ci],
                        b=names[cj],
                        ratio=ratio,
                        count=len(shared),
                        stocks=_format_stock_list(shared, lang, limit=3),
                    )
                )

    overlap_pairs.sort(key=lambda p: (-p["similarity_pct"], -p["shared_count"]))

    if failed:
        warnings.insert(0, t("overlap_load_failed", lang, count=len(failed)))

    return {
        "codes": valid_codes,
        "names": [names[c] for c in valid_codes],
        "similarity_matrix": matrix,
        "overlap_pairs": overlap_pairs,
        "warnings": warnings,
        "failed_codes": failed,
        "overlap_method": "weighted",
    }
