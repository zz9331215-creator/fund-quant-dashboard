"""Tests for portfolio overlap analysis."""

import pandas as pd

from app.services.portfolio import (
    _jaccard_overlap,
    _shared_stocks,
    _weighted_overlap,
    analyze_portfolio_overlap,
)


def _holdings(rows):
    return pd.DataFrame(rows)


def test_shared_stocks_extracts_overlap():
    h1 = _holdings([
        {"stock_code": "600519", "stock_name": "Moutai", "weight": 9.5},
        {"stock_code": "000858", "stock_name": "Wuliangye", "weight": 8.0},
    ])
    h2 = _holdings([
        {"stock_code": "600519", "stock_name": "Moutai", "weight": 7.2},
        {"stock_code": "601318", "stock_name": "Ping An", "weight": 6.0},
    ])
    shared = _shared_stocks(h1, h2)
    assert len(shared) == 1
    assert shared[0]["stock_code"] == "600519"
    assert shared[0]["weight_a"] == 9.5
    assert shared[0]["weight_b"] == 7.2


def test_weighted_overlap_uses_weights():
    h1 = _holdings([
        {"stock_code": "600519", "stock_name": "Moutai", "weight": 10.0},
        {"stock_code": "000858", "stock_name": "Wuliangye", "weight": 5.0},
    ])
    h2 = _holdings([
        {"stock_code": "600519", "stock_name": "Moutai", "weight": 8.0},
        {"stock_code": "601318", "stock_name": "Ping An", "weight": 6.0},
    ])
    weighted = _weighted_overlap(h1, h2)
    jaccard = _jaccard_overlap(h1, h2)
    assert weighted != jaccard
    assert 30 <= weighted <= 70


def test_analyze_portfolio_overlap_structure(monkeypatch):
    class FakeCtx:
        def __init__(self, code, name, holdings):
            self.info = {"name": name, "code": code}
            self.holdings = holdings

    holdings_a = _holdings([
        {"stock_code": "688120", "stock_name": "Stock A", "weight": 10},
        {"stock_code": "600703", "stock_name": "Stock B", "weight": 8},
    ])
    holdings_b = _holdings([
        {"stock_code": "688120", "stock_name": "Stock A", "weight": 9},
        {"stock_code": "688099", "stock_name": "Stock C", "weight": 7},
    ])

    def fake_load(code, **kwargs):
        if code == "111111":
            return FakeCtx(code, "Fund A", holdings_a)
        if code == "222222":
            return FakeCtx(code, "Fund B", holdings_b)
        raise ValueError("unknown")

    monkeypatch.setattr("app.services.portfolio.load_fund_context", fake_load)
    result = analyze_portfolio_overlap(["111111", "222222"], "zh")

    assert len(result["overlap_pairs"]) == 1
    pair = result["overlap_pairs"][0]
    assert pair["shared_count"] == 1
    assert pair["shared_stocks"][0]["stock_name"] == "Stock A"
    assert any("Stock A" in w for w in result["warnings"])
