"""Cached fund data bundle - load once per analysis."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from app.services.data_fetcher import (
    get_fund_basic_info,
    get_fund_holdings,
    get_fund_nav_history,
    normalize_fund_code,
)

_CACHE: dict[str, "FundContext"] = {}


@dataclass
class FundContext:
    code: str
    info: dict[str, Any]
    nav: pd.DataFrame
    holdings: pd.DataFrame


def load_fund_context(fund_code: str, *, use_cache: bool = True) -> FundContext:
    code = normalize_fund_code(fund_code)
    if use_cache and code in _CACHE:
        return _CACHE[code]

    ctx = FundContext(
        code=code,
        info=get_fund_basic_info(code),
        nav=get_fund_nav_history(code),
        holdings=get_fund_holdings(code),
    )
    if use_cache:
        _CACHE[code] = ctx
    return ctx


def clear_fund_cache() -> None:
    _CACHE.clear()
