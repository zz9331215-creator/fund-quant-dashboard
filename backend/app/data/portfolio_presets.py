"""User portfolio presets (Alipay / Ant Fortune holdings)."""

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

# Latest Alipay snapshot (2026-06-26 screenshots, total ~8893.80)
ALIPAY_PORTFOLIO = [
    {"code": "008282", "name": "\u56fd\u6cf0CES\u534a\u5bfc\u4f53\u82af\u7247ETF\u8054\u63a5C", "category": "chip", "market_value": 736.96, "daily_pnl": 32.47, "holding_pnl": 256.96, "holding_pnl_pct": 55.86},
    {"code": "014880", "name": "\u5929\u5f18\u4e2d\u8bc1\u673a\u5668\u4ebaETF\u8054\u63a5C", "category": "tech", "market_value": 560.69, "daily_pnl": -2.34, "holding_pnl": 40.69, "holding_pnl_pct": 8.14},
    {"code": "012920", "name": "\u6613\u65b9\u8fbe\u5168\u7403\u6210\u957f\u7cbe\u9009\u6df7\u5408(QDII)A", "category": "qdii", "market_value": 210.15, "daily_pnl": 9.81, "holding_pnl": 20.15, "holding_pnl_pct": 11.85},
    {"code": "270042", "name": "\u5e7f\u53d1\u7eb3\u65af\u8fbe\u514b100ETF\u8054\u63a5(QDII)A", "category": "qdii", "market_value": 449.79, "daily_pnl": -1.72, "holding_pnl": 9.79, "holding_pnl_pct": 2.33},
    {"code": "017641", "name": "\u6469\u6839\u6807\u666e500\u6307\u6570(QDII)C", "category": "qdii", "market_value": 541.83, "daily_pnl": -0.28, "holding_pnl": 4.95, "holding_pnl_pct": 0.96},
    {"code": "270023", "name": "\u5e7f\u53d1\u5168\u7403\u7cbe\u9009\u80a1\u7968(QDII)A", "category": "qdii", "market_value": 144.77, "daily_pnl": 0.20, "holding_pnl": 4.77, "holding_pnl_pct": 3.98},
    {"code": "008254", "name": "\u534e\u5b9d\u81f4\u8fdc\u6df7\u5408(QDII)C", "category": "qdii", "market_value": 126.24, "daily_pnl": 5.04, "holding_pnl": 2.24, "holding_pnl_pct": 2.67},
    {"code": "022184", "name": "\u5bcc\u56fd\u5168\u7403\u79d1\u6280\u4e92\u8054\u7f51\u80a1\u7968(QDII)C", "category": "qdii", "market_value": 141.68, "daily_pnl": 1.01, "holding_pnl": 1.68, "holding_pnl_pct": 1.40},
    {"code": "162412", "name": "\u534e\u5b9d\u4e2d\u8bc1\u533b\u7597ETF\u8054\u63a5(LOF)A", "category": "medical", "market_value": 0.0, "daily_pnl": -1.02, "holding_pnl": 0.0, "holding_pnl_pct": 0.0, "cumulative_pnl": -17.82},
    {"code": "012733", "name": "\u6613\u65b9\u8fbe\u4eba\u5de5\u667a\u80fdETF\u8054\u63a5A", "category": "tech", "market_value": 11.01, "daily_pnl": 0.37, "holding_pnl": 0.0, "holding_pnl_pct": 0.0, "cumulative_pnl": 1.01},
    {"code": "008086", "name": "\u534e\u590f\u4e2d\u8bc15G\u901a\u4fe1\u4e3b\u9898ETF\u8054\u63a5A", "category": "tech", "market_value": 11.87, "daily_pnl": 0.40, "holding_pnl": 0.0, "holding_pnl_pct": 0.0, "cumulative_pnl": 1.87},
    {"code": "001417", "name": "\u5b89\u4fe1\u521b\u65b0\u5148\u950b\u6df7\u5408A", "category": "growth", "market_value": 21.40, "daily_pnl": 0.92, "holding_pnl": 0.0, "holding_pnl_pct": 0.0, "cumulative_pnl": 1.40},
    {"code": "015967", "name": "\u6c38\u8d62\u534a\u5bfc\u4f53\u4ea7\u4e1a\u667a\u9009\u6df7\u5408C", "category": "chip", "market_value": 20.0, "daily_pnl": 0.0, "holding_pnl": 0.0, "holding_pnl_pct": 0.0},
    {"code": "008087", "name": "\u534e\u590f\u4e2d\u8bc15G\u901a\u4fe1\u4e3b\u9898ETF\u8054\u63a5C", "category": "tech", "market_value": 20.0, "daily_pnl": 0.0, "holding_pnl": 0.0, "holding_pnl_pct": 0.0},
    {"code": "016702", "name": "\u94f6\u534e\u6d77\u5916\u6570\u5b57\u7ecf\u6d4e\u91cf\u5316\u9009\u80a1\u6df7\u5408(QDII)C", "category": "qdii", "market_value": 207.85, "daily_pnl": 2.14, "holding_pnl": -0.11, "holding_pnl_pct": -0.06},
    {"code": "016440", "name": "\u5e7f\u53d1\u7535\u529b\u516c\u7528\u4e8b\u4e1aETF\u8054\u63a5C", "category": "utility", "market_value": 199.29, "daily_pnl": -3.50, "holding_pnl": -20.71, "holding_pnl_pct": -9.42, "cumulative_pnl": -23.16},
    {"code": "004432", "name": "\u5357\u65b9\u6709\u8272\u91d1\u5c5eETF\u8054\u63a5C", "category": "commodity", "market_value": 407.52, "daily_pnl": -11.59, "holding_pnl": -83.19, "holding_pnl_pct": -16.95},
    {"code": "001040", "name": "\u56fd\u6295\u745e\u94f6\u8fdb\u53d6\u56de\u62a5\u6df7\u5408A", "category": "commodity", "market_value": 196.60, "daily_pnl": -11.78, "holding_pnl": -153.40, "holding_pnl_pct": -43.83},
    {"code": "008142", "name": "\u5de5\u94f6\u745e\u4fe1\u9ec4\u91d1ETF\u8054\u63a5C", "category": "gold", "market_value": 922.72, "daily_pnl": -20.52, "holding_pnl": -227.99, "holding_pnl_pct": -19.81},
    {"code": "004253", "name": "\u56fd\u6cf0\u9ec4\u91d1ETF\u8054\u63a5C", "category": "gold", "market_value": 1758.57, "daily_pnl": -38.84, "holding_pnl": -361.43, "holding_pnl_pct": -17.13},
    {"code": "020341", "name": "\u5de5\u94f6\u9ec4\u91d1ETF\u8054\u63a5E", "category": "gold", "market_value": 919.54, "daily_pnl": -20.42, "holding_pnl": -380.46, "holding_pnl_pct": -29.27},
    {"code": "014661", "name": "\u5929\u5f18\u4e0a\u6d77\u91d1ETF\u8054\u63a5C", "category": "gold", "market_value": 1045.64, "daily_pnl": -29.02, "holding_pnl": -454.36, "holding_pnl_pct": -30.29},
]

MAX_OVERLAP_FUNDS = 8
