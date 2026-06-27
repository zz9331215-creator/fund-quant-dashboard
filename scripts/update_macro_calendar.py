#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prune past macro calendar entries and extend FOMC dates when needed.

Usage:
  python scripts/update_macro_calendar.py
  python scripts/update_macro_calendar.py --dry-run
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path

CALENDAR_PATH = Path(__file__).resolve().parents[1] / "backend" / "app" / "data" / "macro_calendar.json"

# Typical FOMC meeting months (approximate; verify against Fed calendar yearly)
FOMC_MONTHS = (1, 3, 5, 6, 7, 9, 11, 12)


def _parse_date(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%d")


def _dedupe_mag7(rows: list[dict]) -> list[dict]:
    seen: set[tuple[str, str]] = set()
    out: list[dict] = []
    for row in sorted(rows, key=lambda r: r["date"]):
        key = (row["ticker"], row["date"])
        if key in seen:
            continue
        seen.add(key)
        out.append(row)
    return out


def _prune_past(rows: list[dict], today: datetime) -> list[dict]:
    return [row for row in rows if _parse_date(row["date"]) >= today]


def _extend_fomc(existing: list[dict], today: datetime, target_year: int) -> list[dict]:
    dates = {_parse_date(row["date"]) for row in existing}
    year = today.year
    while year <= target_year:
        for month in FOMC_MONTHS:
            # Mid-month placeholder; manual review recommended after auto-extend
            candidate = datetime(year, month, 15)
            if candidate < today:
                continue
            if candidate not in dates:
                existing.append({
                    "date": candidate.strftime("%Y-%m-%d"),
                    "title_key": "macro_event_us_fed",
                })
                dates.add(candidate)
        year += 1
    existing.sort(key=lambda r: r["date"])
    return existing


def update_calendar(dry_run: bool = False) -> dict:
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    with CALENDAR_PATH.open(encoding="utf-8") as f:
        data = json.load(f)

    before = {
        "fomc": len(data.get("fomc", [])),
        "mag7": len(data.get("mag7_earnings", [])),
    }

    fomc = _prune_past(data.get("fomc", []), today)
    fomc = _extend_fomc(fomc, today, today.year + 1)

    mag7 = _dedupe_mag7(_prune_past(data.get("mag7_earnings", []), today))

    updated = {
        "fomc": fomc,
        "mag7_earnings": mag7,
    }

    if not dry_run:
        with CALENDAR_PATH.open("w", encoding="utf-8") as f:
            json.dump(updated, f, ensure_ascii=False, indent=2)
            f.write("\n")

    return {
        "path": str(CALENDAR_PATH),
        "before": before,
        "after": {"fomc": len(fomc), "mag7": len(mag7)},
        "dry_run": dry_run,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Update macro_calendar.json")
    parser.add_argument("--dry-run", action="store_true", help="Show changes without writing")
    args = parser.parse_args()
    result = update_calendar(dry_run=args.dry_run)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
