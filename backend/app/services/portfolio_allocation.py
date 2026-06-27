"""Portfolio sector allocation weighted by market value."""

from __future__ import annotations

from app.data.portfolio_presets import CATEGORY_SECTOR_EN, CATEGORY_SECTOR_ZH
from app.i18n import normalize_lang


def compute_allocation(funds: list[dict], lang: str = "zh") -> dict:
    lang = normalize_lang(lang)
    sector_map = CATEGORY_SECTOR_EN if lang == "en" else CATEGORY_SECTOR_ZH
    buckets: dict[str, float] = {}
    total = 0.0

    for f in funds:
        mv = f.get("market_value")
        if mv is None or mv <= 0:
            continue
        cat = f.get("category") or "other"
        label = sector_map.get(cat, cat)
        buckets[label] = buckets.get(label, 0.0) + float(mv)
        total += float(mv)

    slices = []
    for label, value in sorted(buckets.items(), key=lambda x: -x[1]):
        pct = round(value / total * 100, 2) if total else 0
        slices.append({"label": label, "value": round(value, 2), "pct": pct})

    return {
        "total_value": round(total, 2),
        "slices": slices,
        "fund_count": len(funds),
    }
