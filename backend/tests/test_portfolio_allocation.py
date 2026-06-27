"""Tests for portfolio allocation."""

from app.services.portfolio_allocation import compute_allocation


def test_compute_allocation_groups_by_category():
    funds = [
        {"code": "008282", "category": "chip", "market_value": 500},
        {"code": "014880", "category": "tech", "market_value": 300},
        {"code": "008142", "category": "gold", "market_value": 200},
    ]
    result = compute_allocation(funds, "zh")
    assert result["total_value"] == 1000
    assert result["fund_count"] == 3
    assert len(result["slices"]) == 3
    assert result["slices"][0]["pct"] == 50.0
    assert result["slices"][0]["value"] == 500


def test_compute_allocation_skips_zero_market_value():
    funds = [
        {"code": "008282", "category": "chip", "market_value": 0},
        {"code": "014880", "category": "tech", "market_value": 100},
    ]
    result = compute_allocation(funds, "en")
    assert result["total_value"] == 100
    assert len(result["slices"]) == 1


def test_compute_allocation_empty():
    result = compute_allocation([], "zh")
    assert result["total_value"] == 0
    assert result["slices"] == []
