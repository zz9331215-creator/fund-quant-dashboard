"""FastAPI routes."""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.data.holdings_store import get_default_holdings, load_holdings, merge_holdings_override, save_holdings
from app.data.portfolio_presets import ALIPAY_PORTFOLIO
from app.i18n import normalize_lang, t
from app.models.schemas import (
    FundAnalyzeRequest,
    FundAnalysisResponse,
    HoldingsRefreshRequest,
    HoldingsSyncRequest,
    PortfolioHoldingsRequest,
    PortfolioOverlapRequest,
    StressTestRequest,
)
from app.services.analyzer import analyze_fund
from app.services.holdings_refresh import refresh_daily_from_nav, sync_alipay_import
from app.services.portfolio import analyze_portfolio_overlap
from app.services.stress_test import get_scenarios, run_stress_test

app = FastAPI(
    title="Fund Quant Dashboard API",
    description="All-weather fund quant dashboard - tactical timing + master value dual system",
    version="1.1.0",
)


class UTF8JSONMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)
        content_type = response.headers.get("content-type", "")
        if content_type.startswith("application/json") and "charset" not in content_type:
            response.headers["content-type"] = "application/json; charset=utf-8"
        return response


app.add_middleware(UTF8JSONMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health(lang: str = Query(default="zh")):
    lang = normalize_lang(lang)
    return {"status": "ok", "message": t("health_ok", lang), "lang": lang}


@app.get("/api/scenarios")
def list_scenarios(lang: str = Query(default="zh")):
    lang = normalize_lang(lang)
    scenarios = get_scenarios(lang)
    return {"scenarios": [{"key": k, "label": v["label"]} for k, v in scenarios.items()]}


@app.get("/api/portfolio/presets")
def portfolio_presets():
    return {
        "source": "alipay",
        "label": "Alipay / Ant Fortune",
        "funds": get_default_holdings(),
        "count": len(ALIPAY_PORTFOLIO),
    }


@app.get("/api/portfolio/holdings")
def get_holdings():
    funds = load_holdings()
    return {"funds": funds, "count": len(funds)}


@app.put("/api/portfolio/holdings")
def put_holdings(req: PortfolioHoldingsRequest):
    funds = save_holdings([f.model_dump(exclude_none=False) for f in req.funds])
    return {"funds": funds, "count": len(funds), "saved": True}


@app.post("/api/portfolio/holdings/refresh-daily")
def refresh_holdings_daily(req: HoldingsRefreshRequest):
    funds = [f.model_dump(exclude_none=False) for f in req.funds]
    if not funds:
        funds = load_holdings()
    updated, meta = refresh_daily_from_nav(funds, force=req.force, persist=True)
    return {"funds": updated, "count": len(updated), **meta}


@app.post("/api/portfolio/holdings/sync-alipay")
def sync_holdings_alipay(req: HoldingsSyncRequest):
    current = [f.model_dump(exclude_none=False) for f in req.funds]
    imported = [f.model_dump(exclude_none=False) for f in req.imported]
    if not current:
        current = load_holdings()
    updated, meta = sync_alipay_import(current, imported, persist=True)
    return {"funds": updated, "count": len(updated), **meta}


@app.post("/api/analyze", response_model=FundAnalysisResponse)
def analyze(req: FundAnalyzeRequest):
    lang = normalize_lang(req.lang)
    if not req.fund_code.strip():
        raise HTTPException(status_code=400, detail=t("err_fund_code_required", lang))
    return analyze_fund(
        req.fund_code.strip(),
        req.portfolio_codes,
        lang,
        req.holdings or None,
    )


@app.post("/api/portfolio/overlap")
def portfolio_overlap(req: PortfolioOverlapRequest):
    lang = normalize_lang(req.lang)
    return analyze_portfolio_overlap(req.fund_codes, lang)


@app.post("/api/stress-test")
def stress_test(req: StressTestRequest):
    lang = normalize_lang(req.lang)
    if not req.fund_codes:
        raise HTTPException(status_code=400, detail=t("err_fund_required", lang))
    return run_stress_test(req.fund_codes, req.scenario, lang)
