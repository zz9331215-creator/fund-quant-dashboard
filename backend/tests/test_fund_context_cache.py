"""Fund context cache TTL tests."""

import time

import pandas as pd
import pytest

from app.services import fund_context as fc


@pytest.fixture(autouse=True)
def clear_cache():
    fc.clear_fund_cache()
    yield
    fc.clear_fund_cache()


def _fake_ctx(source: str) -> fc.FundContext:
    return fc.FundContext(
        code="008282",
        info={"name": "Test", "code": "008282"},
        nav=pd.DataFrame(),
        holdings=pd.DataFrame(),
        provenance={"nav_source": source, "holdings_source": source},
    )


def test_mock_cache_expires_faster(monkeypatch):
    monkeypatch.setattr(fc, "MOCK_CACHE_TTL", 0.05)
    monkeypatch.setattr(fc, "LIVE_CACHE_TTL", 10.0)

    ctx = _fake_ctx("mock")
    fc._CACHE["008282"] = (ctx, time.time())
    assert fc.load_fund_context("008282") is ctx

    time.sleep(0.08)
    calls = {"n": 0}

    def fake_info(c):
        calls["n"] += 1
        return {"name": "Test", "code": c}, "live"

    monkeypatch.setattr(fc, "get_fund_basic_info", fake_info)
    monkeypatch.setattr(
        fc,
        "get_fund_nav_history_with_meta",
        lambda c: (pd.DataFrame(), {"nav_source": "live"}),
    )
    monkeypatch.setattr(
        fc,
        "get_fund_holdings_with_meta",
        lambda c, info: (pd.DataFrame(), {"holdings_source": "live"}),
    )

    fc.load_fund_context("008282", force_refresh=False)
    assert calls["n"] == 1


def test_qdii_proxy_uses_mock_ttl():
    ctx = _fake_ctx("live")
    ctx.provenance = {"nav_source": "live", "holdings_source": "qdii_proxy"}
    assert fc._is_mock_ctx(ctx) is True
