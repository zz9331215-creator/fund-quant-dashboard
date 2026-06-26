# -*- coding: utf-8 -*-
"""AkShare API column names and indicators (unicode-safe)."""

COL_US_BOND_10Y = "\u7f8e\u56fd\u56fd\u503a\u6536\u76ca\u738710\u5e74"
COL_CN_BOND_10Y = "\u4e2d\u56fd\u56fd\u503a\u6536\u76ca\u738710\u5e74"
COL_BOARD_NAME = "\u677f\u5757\u540d\u79f0"
SYMBOL_NORTHBOUND = "\u5317\u4e0a"

INDICATOR_NAV_TREND = "\u5355\u4f4d\u51c0\u503c\u8d70\u52bf"

KEY_FUND_NAME = "\u57fa\u91d1\u540d\u79f0"
KEY_FUND_TYPE = "\u57fa\u91d1\u7c7b\u578b"
KEY_MANAGER = "\u57fa\u91d1\u7ecf\u7406"
KEY_COMPANY = "\u57fa\u91d1\u516c\u53f8"
KEY_SCALE = "\u6700\u65b0\u89c4\u6a21"

FALLBACK_FUND_PREFIX = "Fund "

FALLBACK_STOCKS = [
    ("600519", "\u8d35\u5dde\u8305\u53f0"),
    ("000858", "\u4e94\u7cae\u6db2"),
    ("601318", "\u4e2d\u56fd\u5e73\u5b89"),
    ("300750", "\u5b81\u5fb7\u65f6\u4ee3"),
    ("002594", "\u6bd4\u4e9a\u8fea"),
]

def col_has_code(name: str) -> bool:
    return "\u4ee3\u7801" in name

def col_has_short_name(name: str) -> bool:
    return "\u7b80\u79f0" in name or "\u540d\u79f0" in name

def col_has_nav_date(name: str) -> bool:
    return "\u51c0\u503c" in name and "\u65e5\u671f" in name

def col_has_unit_nav(name: str) -> bool:
    return "\u5355\u4f4d\u51c0\u503c" in name or name == "\u51c0\u503c"

def col_has_stock_code(name: str) -> bool:
    return "\u80a1\u7968\u4ee3\u7801" in name

def col_has_stock_name(name: str) -> bool:
    return "\u80a1\u7968\u7b80\u79f0" in name or "\u540d\u79f0" in name

def col_has_weight(name: str) -> bool:
    return "\u5360\u51c0\u503c" in name
