"""Pydantic schemas for API request/response."""

from typing import Any, Optional
from pydantic import BaseModel, Field


class FundAnalyzeRequest(BaseModel):
    fund_code: str = Field(..., examples=["008282", "161725"])
    portfolio_codes: list[str] = Field(default_factory=list)
    holdings: list[dict[str, Any]] = Field(default_factory=list)
    lang: str = Field(default="zh", examples=["zh", "en"])


class PortfolioFund(BaseModel):
    code: str
    name: str = ""
    category: str = ""
    market_value: Optional[float] = None
    daily_pnl: Optional[float] = None
    holding_pnl: Optional[float] = None
    holding_pnl_pct: Optional[float] = None
    cumulative_pnl: Optional[float] = None
    daily_source: Optional[str] = None
    synced_at: Optional[str] = None
    nav_daily_pct: Optional[float] = None
    daily_refreshed_at: Optional[str] = None


class PortfolioHoldingsRequest(BaseModel):
    funds: list[PortfolioFund] = Field(default_factory=list)


class MacroIntelRequest(BaseModel):
    fund_code: str
    lang: str = Field(default="zh", examples=["zh", "en"])
    portfolio_funds: list[PortfolioFund] = Field(default_factory=list)
    force_refresh: bool = False


class MacroEmailRequest(BaseModel):
    to_email: str
    fund_code: str = Field(default="008282")
    lang: str = Field(default="zh", examples=["zh", "en"])
    portfolio_funds: list[PortfolioFund] = Field(default_factory=list)


class HoldingsRefreshRequest(BaseModel):
    funds: list[PortfolioFund] = Field(default_factory=list)
    force: bool = False


class HoldingsSyncRequest(BaseModel):
    funds: list[PortfolioFund] = Field(default_factory=list)
    imported: list[PortfolioFund] = Field(default_factory=list)


class GaugeMetric(BaseModel):
    label: str
    value: float
    unit: str = ""
    level: str  # low / medium / high / extreme
    description: str


class ValuePyramidCard(BaseModel):
    title: str
    score: float
    max_score: float = 100
    status: str  # pass / warn / fail
    details: dict[str, Any]
    tip: str


class ActionGuide(BaseModel):
    scenario: str
    conclusion: str
    action: str
    action_code: str  # BUY_3X / PAUSE_DCA / HOLD / REDUCE / ROTATE
    confidence: float


class FundAnalysisResponse(BaseModel):
    fund_code: str
    fund_name: str
    alpha_score: float
    alpha_level: str
    gauges: dict[str, GaugeMetric]
    value_pyramid: list[ValuePyramidCard]
    action_guide: ActionGuide
    stress_test: dict[str, Any]
    portfolio_overlap: Optional[dict[str, Any]] = None
    macro_banner: list[str]
    macro_intel: dict[str, Any] = Field(default_factory=dict)
    raw_scores: dict[str, float]
    position_metrics: dict[str, Any] = Field(default_factory=dict)
    data_quality: dict[str, Any] = Field(default_factory=dict)
    lang: str = "zh"


class PortfolioOverlapRequest(BaseModel):
    fund_codes: list[str] = Field(..., min_length=2)
    lang: str = Field(default="zh", examples=["zh", "en"])


class StressTestRequest(BaseModel):
    fund_codes: list[str]
    scenario: str = "liquidity_crush"  # liquidity_crush / us_drawdown_20 / chip_crash
    lang: str = Field(default="zh", examples=["zh", "en"])
