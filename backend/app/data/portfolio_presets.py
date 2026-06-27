"""Demo portfolio presets (no personal data). Import your own via UI."""

from __future__ import annotations

CATEGORY_SECTOR_ZH = {
    "chip": "\u534a\u5bfc\u4f53",
    "tech": "\u79d1\u6280\u5236\u9020",
    "qdii": "\u6d77\u5916 QDII",
    "growth": "\u6210\u957f\u578b\u6df7\u5408",
    "theme": "\u4e3b\u9898\u6982\u5ff5",
    "utility": "\u7535\u529b\u516c\u7528",
    "commodity": "\u5927\u5b97\u5546\u54c1",
    "gold": "\u9ec4\u91d1\u8d35\u91d1\u5c5e",
    "medical": "\u533b\u7597\u5065\u5eb7",
}

CATEGORY_SECTOR_EN = {
    "chip": "Semiconductor",
    "tech": "Tech Manufacturing",
    "qdii": "Overseas QDII",
    "growth": "Growth Hybrid",
    "theme": "Thematic",
    "utility": "Utilities",
    "commodity": "Commodities",
    "gold": "Gold",
    "medical": "Healthcare",
    "semiconductor": "Semiconductor",
    "robot": "Robotics",
    "ai": "AI",
    "5g": "5G Telecom",
    "us_equity": "US Equity",
    "hk_tech": "HK Tech",
    "metal": "Non-ferrous Metals",
    "oil": "Oil & Gas",
    "game": "Gaming",
    "digital": "Digital Economy",
    "fintech": "Fintech",
    "dividend": "Dividend Low-Vol",
    "silver": "Silver",
}

# Demo funds only ¡ª replace via Alipay import in the UI
ALIPAY_PORTFOLIO = [
    {"code": "008282", "name": "\u56fd\u6cf0CES\u534a\u5bfc\u4f53\u82af\u7247ETF\u8054\u63a5C", "category": "chip", "market_value": 500.0, "daily_pnl": 0.0, "holding_pnl": 0.0, "holding_pnl_pct": 0.0},
    {"code": "014880", "name": "\u5929\u5f18\u4e2d\u8bc1\u673a\u5668\u4ebaETF\u8054\u63a5C", "category": "tech", "market_value": 300.0, "daily_pnl": 0.0, "holding_pnl": 0.0, "holding_pnl_pct": 0.0},
    {"code": "270042", "name": "\u5e7f\u53d1\u7eb3\u65af\u8fbe\u514b100ETF\u8054\u63a5(QDII)A", "category": "qdii", "market_value": 400.0, "daily_pnl": 0.0, "holding_pnl": 0.0, "holding_pnl_pct": 0.0},
    {"code": "017641", "name": "\u6469\u6839\u6807\u666e500\u6307\u6570(QDII)C", "category": "qdii", "market_value": 350.0, "daily_pnl": 0.0, "holding_pnl": 0.0, "holding_pnl_pct": 0.0},
    {"code": "008142", "name": "\u5de5\u94f6\u745e\u4fe1\u9ec4\u91d1ETF\u8054\u63a5C", "category": "gold", "market_value": 600.0, "daily_pnl": 0.0, "holding_pnl": 0.0, "holding_pnl_pct": 0.0},
    {"code": "004432", "name": "\u5357\u65b9\u6709\u8272\u91d1\u5c5eETF\u8054\u63a5C", "category": "commodity", "market_value": 250.0, "daily_pnl": 0.0, "holding_pnl": 0.0, "holding_pnl_pct": 0.0},
]

MAX_OVERLAP_FUNDS = 8
