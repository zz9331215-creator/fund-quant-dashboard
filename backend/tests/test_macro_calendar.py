"""Macro calendar and alerts tests."""

from datetime import datetime

from app.services.macro_calendar import alerts_within_days, upcoming_mag7_earnings, _upcoming_fomc


def test_fomc_dates_sorted():
    items = _upcoming_fomc(4, from_date=datetime(2026, 1, 1))
    assert len(items) >= 2
    dates = [i["date"] for i in items]
    assert dates == sorted(dates)


def test_mag7_has_tickers():
    items = upcoming_mag7_earnings(5, from_date=datetime(2026, 6, 1))
    assert items
    assert all(i["ticker"] in {"AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "TSLA"} for i in items)


def test_alerts_structure():
    alerts = alerts_within_days(7, "en")
    for a in alerts:
        assert "title" in a and "body" in a and "alert_type" in a
