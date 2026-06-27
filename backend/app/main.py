"""FastAPI routes."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.data.holdings_store import get_default_holdings, load_holdings, merge_holdings_override, save_holdings
from app.data.portfolio_presets import ALIPAY_PORTFOLIO
from app.i18n import normalize_lang, t
from app.models.schemas import (
    FundAnalyzeRequest,
    FundAnalysisResponse,
    HoldingsRefreshRequest,
    HoldingsSyncRequest,
    MacroEmailRequest,
    MacroIntelRequest,
    PortfolioHoldingsRequest,
    PortfolioOverlapRequest,
    StressTestRequest,
)
from app.services.analyzer import analyze_fund
from app.services.email_service import smtp_configured
from app.services.holdings_refresh import refresh_daily_from_nav, sync_alipay_import
from app.services.macro_digest import build_daily_digest, get_macro_alerts, send_daily_digest_email
from app.services.macro_intel import build_macro_intel, get_macro_intel_if_cached
from app.services.portfolio import analyze_portfolio_overlap
from app.services.portfolio_allocation import compute_allocation
from app.services.scheduler import start_digest_scheduler
from app.services.stress_test import get_scenarios, run_stress_test

CORS_ORIGINS = [
    "http://127.0.0.1:5173",
    "http://localhost:5173",
    "http://127.0.0.1:8080",
    "http://localhost:8080",
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_digest_scheduler()
    yield


app = FastAPI(
    title="Fund Quant Dashboard API",
    description="All-weather fund quant dashboard - tactical timing + master value dual system",
    version="1.2.0",
    lifespan=lifespan,
)


class UTF8JSONMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        content_type = response.headers.get("content-type", "")
        if content_type.startswith("application/json") and "charset" not in content_type:
            response.headers["content-type"] = "application/json; charset=utf-8"
        return response


app.add_middleware(UTF8JSONMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    if isinstance(exc, HTTPException):
        raise exc
    lang = normalize_lang(request.query_params.get("lang", "zh"))
    return JSONResponse(
        status_code=500,
        content={"detail": t("err_internal", lang), "error_code": "internal_error"},
    )


@app.get("/api/health")
def health(lang: str = Query(default="zh")):
    lang = normalize_lang(lang)
    return {
        "status": "ok",
        "message": t("health_ok", lang),
        "lang": lang,
        "version": app.version,
    }


@app.get("/api/macro/email/status")
def macro_email_status():
    from app.config import DIGEST_EMAIL_TO, DIGEST_EMAIL_HOUR

    return {
        "smtp_configured": smtp_configured(),
        "digest_recipient": bool(DIGEST_EMAIL_TO.strip()),
        "digest_hour": DIGEST_EMAIL_HOUR,
    }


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


@app.post("/api/portfolio/allocation")
def portfolio_allocation(req: PortfolioHoldingsRequest, lang: str = Query(default="zh")):
    lang = normalize_lang(lang)
    funds = [f.model_dump(exclude_none=False) for f in req.funds]
    if not funds:
        funds = load_holdings()
    return compute_allocation(funds, lang)


@app.get("/api/macro/intel")
def macro_intel_get(
    fund_code: str = Query(default="008282"),
    lang: str = Query(default="zh"),
    force: bool = Query(default=False),
):
    lang = normalize_lang(lang)
    if not fund_code.strip():
        raise HTTPException(status_code=400, detail=t("err_fund_code_required", lang))
    return build_macro_intel(fund_code.strip(), lang, use_cache=not force)


@app.post("/api/macro/intel")
def macro_intel_post(req: MacroIntelRequest):
    lang = normalize_lang(req.lang)
    if not req.fund_code.strip():
        raise HTTPException(status_code=400, detail=t("err_fund_code_required", lang))
    portfolio = [f.model_dump(exclude_none=False) for f in req.portfolio_funds]
    return build_macro_intel(
        req.fund_code.strip(),
        lang,
        portfolio_funds=portfolio or None,
        use_cache=not req.force_refresh,
    )


@app.get("/api/macro/alerts")
def macro_alerts(
    days: int = Query(default=3, ge=1, le=14),
    lang: str = Query(default="zh"),
):
    lang = normalize_lang(lang)
    return get_macro_alerts(days, lang)


@app.post("/api/macro/digest")
def macro_digest(req: MacroIntelRequest):
    lang = normalize_lang(req.lang)
    if not req.fund_code.strip():
        raise HTTPException(status_code=400, detail=t("err_fund_code_required", lang))
    portfolio = [f.model_dump(exclude_none=False) for f in req.portfolio_funds]
    return build_daily_digest(req.fund_code.strip(), lang, portfolio or None)


@app.post("/api/macro/email/send")
def macro_email_send(req: MacroEmailRequest):
    lang = normalize_lang(req.lang)
    if not req.to_email.strip():
        raise HTTPException(status_code=400, detail=t("err_email_required", lang))
    portfolio = [f.model_dump(exclude_none=False) for f in req.portfolio_funds]
    result = send_daily_digest_email(
        req.to_email.strip(),
        req.fund_code.strip() or "008282",
        lang,
        portfolio or None,
    )
    if not result.get("ok"):
        err = result.get("error", "send_failed")
        if err == "smtp_not_configured":
            raise HTTPException(status_code=503, detail=t("err_smtp_not_configured", lang))
        raise HTTPException(status_code=502, detail=t("err_email_send_failed", lang, detail=err))
    return result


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
