# -*- coding: utf-8 -*-
from pathlib import Path


def u(s: str) -> str:
    out = []
    for c in s:
        if c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\\":
            out.append("\\\\")
        elif c == "'":
            out.append("\\'")
        elif ord(c) > 127:
            out.append(f"\\u{ord(c):04x}")
        else:
            out.append(c)
    return "".join(out)


zh = {
    "app": {
        "title": "\u5168\u5929\u5019\u57fa\u91d1\u91cf\u5316\u51b3\u7b56\u4eea\u8868\u76d8",
        "subtitle": "\u6280\u672f\u62e9\u65f6 \u00d7 \u5927\u5e08\u4ef7\u503c \u00b7 \u53cc\u7cfb\u7edf\u534f\u540c",
        "fundPlaceholder": "\u8f93\u5165\u57fa\u91d1\u4ee3\u7801\uff0c\u5982 008282",
        "portfolioPlaceholder": "\u6301\u4ed3\u57fa\u91d1\uff08\u9017\u53f7\u5206\u9694\uff0c\u53ef\u9009\uff09",
        "analyze": "\u5168\u76d8\u7a7f\u900f\u5206\u6790",
        "analyzing": "\u5206\u6790\u4e2d...",
        "monitoring": "\u5f53\u524d\u76d1\u63a7",
        "alphaScore": "\u91cf\u5316\u62e9\u65f6\u8bc4\u5206",
        "tacticalTitle": "\u6218\u672f\u4e09\u8054\u8868",
        "tacticalSub": "\u4f30\u503c \u00b7 \u60c5\u7eea \u00b7 \u8d8b\u52bf \u2014 \u4eca\u5929\u5904\u4e8e\u4ec0\u4e48\u4f4d\u7f6e\uff1f",
        "scoreBreakdown": "\u5206\u9879\u5f97\u5206",
        "overlapWarn": "\u6301\u4ed3\u91cd\u53e0\u9884\u8b66",
        "stressTitle": "\u538b\u529b\u6d4b\u8bd5\u6a21\u62df\u5668",
        "rerunStress": "\u91cd\u65b0\u6a21\u62df",
        "stressSummary": "\u60c5\u666f\u300c{scenario}\u300d\u4e0b\uff0c\u7ec4\u5408\u9884\u4f30\u6700\u5927\u4e8f\u635f",
        "recoveryDays": "\u6062\u590d\u7ea6 {days} \u5929",
        "emptyTitle": "\u8f93\u5165\u57fa\u91d1\u4ee3\u7801\uff0c\u542f\u52a8\u91cf\u5316\u7a7f\u900f\u5206\u6790",
        "emptySub": "\u652f\u6301\u4f30\u503c\u5206\u4f4d\u3001\u60c5\u7eea\u6e29\u5ea6\u3001\u8d8b\u52bf\u62e5\u6324\u5ea6\u3001\u5927\u5e08\u4ef7\u503c\u91d1\u5b57\u5854\u3001\u884c\u52a8\u6307\u5357\u4e0e\u538b\u529b\u6d4b\u8bd5",
        "errCodeRequired": "\u8bf7\u8f93\u5165\u57fa\u91d1\u4ee3\u7801",
        "errAnalyzeFailed": "\u5206\u6790\u5931\u8d25\uff0c\u8bf7\u786e\u8ba4\u540e\u7aef\u5df2\u542f\u52a8",
        "errStressFailed": "\u538b\u529b\u6d4b\u8bd5\u5931\u8d25",
        "fundTypeNotice": "\u5206\u6790\u5bf9\u8c61\u4e3a\u652f\u4ed8\u5b9d/\u5929\u5929\u57fa\u91d1\u7b49\u5e73\u53f0\u7684\u516c\u52df\u57fa\u91d1\uff0c\u7a7f\u900f\u5176\u5e95\u5c42\u91cd\u4ed3\u80a1\uff08\u975e\u76f4\u63a5\u4e70\u80a1\u7968\uff09",
        "alipayTitle": "\u6211\u7684\u652f\u4ed8\u5b9d\u57fa\u91d1\u6301\u4ed3",
        "loadAlipay": "\u8f7d\u5165\u652f\u4ed8\u5b9d\u6301\u4ed3",
        "analyzingHint": "\u9996\u6b21\u5206\u6790\u9700\u62c9\u53d6\u57fa\u91d1\u6570\u636e\uff0c\u7ea6 30-90 \u79d2\uff0c\u8bf7\u52ff\u5173\u95ed\u9875\u9762",
        "langZh": "\u4e2d\u6587",
        "selectFundHint": "\u70b9\u51fb\u4e0b\u65b9\u57fa\u91d1\u9009\u62e9\u8981\u5206\u6790\u7684\u4e3b\u57fa\u91d1",
        "portfolioCount": "\u5171 {count} \u53ea\u57fa\u91d1",
        "dailyReturn": "\u5f53\u65e5\u6536\u76ca",
        "relatedSectors": "\u5173\u8054\u677f\u5757",
        "holdingReturn": "\u6301\u6709\u6536\u76ca",
        "marketValue": "\u6301\u4ed3\u5e02\u503c",
        "topHoldings": "\u524d\u4e09\u5927\u91cd\u4ed3",
        "navOnlyHint": "\u672a\u5bfc\u5165\u6301\u4ed3\u6570\u636e\uff0c\u4ec5\u663e\u793a\u51c0\u503c\u6da8\u8dcc",
        "holdingNoData": "\u8f7d\u5165\u652f\u4ed8\u5b9d\u6301\u4ed3\u540e\u663e\u793a\u4e2a\u4eba\u6536\u76ca",
        "chipDaily": "\u65e5",
        "chipHolding": "\u6301",
        "portfolioTotal": "\u603b\u5e02\u503c \u00a5{value}",
        "editHoldings": "\u7f16\u8f91\u6301\u4ed3",
        "hideEditor": "\u6536\u8d77\u7f16\u8f91",
        "editorHint": "\u4ece\u652f\u4ed8\u5b9d\u622a\u56fe\u590d\u5236\u6700\u65b0\u6570\u636e\u5230\u4e0b\u8868\uff0c\u70b9\u4fdd\u5b58\u540e\u7acb\u5373\u751f\u6548\uff08\u65e0\u9700\u6539\u4ee3\u7801\uff09",
        "colCode": "\u4ee3\u7801",
        "colName": "\u540d\u79f0",
        "colCategory": "\u677f\u5757",
        "colMarketValue": "\u5e02\u503c",
        "colDailyPnl": "\u65e5\u6536\u76ca",
        "colHoldingPnl": "\u6301\u6709\u6536\u76ca",
        "colHoldingPct": "\u6301\u6709%",
        "addFund": "+ \u6dfb\u52a0",
        "saveHoldings": "\u4fdd\u5b58\u6301\u4ed3",
        "resetDefaults": "\u6062\u590d\u9ed8\u8ba4",
        "portfolioDaily": "\u4eca\u65e5\u6536\u76ca {value}",
        "portfolioHolding": "\u6301\u6709\u6536\u76ca {value}",
        "fromAlipay": "\u652f\u4ed8\u5b9d\u6570\u636e",
        "navCompare": "\u51c0\u503c\u6da8\u8dcc",
        "errNoFunds": "\u81f3\u5c11\u4fdd\u7559\u4e00\u53ea\u6709\u4ee3\u7801\u7684\u57fa\u91d1",
        "importAlipayTitle": "\u5feb\u901f\u5bfc\u5165\u652f\u4ed8\u5b9d\u6570\u636e",
        "importAlipayPlaceholder": "\u6bcf\u884c\u4e00\u53ea\uff0c\u683c\u5f0f\uff1a\u4ee3\u7801,\u5e02\u503c,\u65e5\u6536\u76ca,\u6301\u6709\u6536\u76ca,\u6301\u6709%\n\u793a\u4f8b\uff1a008282,736.96,32.47,256.96,55.86",
        "importAlipayBtn": "\u5bfc\u5165\u5e76\u540c\u6b65",
        "importAlipayHint": "\u5bfc\u5165\u540e\u4eca\u65e5\u6536\u76ca\u4ee5\u652f\u4ed8\u5b9d\u4e3a\u51c6\uff1b\u6b21\u65e5\u81ea\u52a8\u5207\u56de\u51c0\u503c\u66f4\u65b0\u3002\u53ef\u7528\u8868\u683c\u7c98\u8d34\u591a\u884c\u3002",
        "refreshDailyBtn": "\u7acb\u5373\u5237\u65b0\u65e5\u6536\u76ca",
        "forceRefreshDailyBtn": "\u5f3a\u5236\u51c0\u503c\u5237\u65b0",
        "statusAlipay": "\u652f\u4ed8\u5b9d\u540c\u6b65 {time}",
        "statusNav": "\u51c0\u503c\u81ea\u52a8\u66f4\u65b0 {time}",
        "statusAlipayPartial": "{count} \u53ea\u4eca\u65e5\u652f\u4ed8\u5b9d\u6570\u636e",
        "errImportParse": "\u672a\u8bc6\u522b\u5230\u6709\u6548\u6570\u636e\uff0c\u8bf7\u68c0\u67e5\u683c\u5f0f",
        "errImportFailed": "\u540c\u6b65\u5931\u8d25\uff0c\u8bf7\u786e\u8ba4\u540e\u7aef\u5df2\u542f\u52a8",
        "refreshingDaily": "\u65e5\u6536\u76ca\u66f4\u65b0\u4e2d...",
        "allocationTitle": "\u6301\u4ed3\u677f\u5757\u5206\u5e03",
        "overlapMatrixTitle": "\u6301\u4ed3\u76f8\u4f3c\u5ea6\u77e9\u9635",
        "overlapDetailTitle": "\u91cd\u5408\u4ed3\u4f4d\u660e\u7ec6",
        "overlapSimilarity": "\u76f8\u4f3c\u5ea6 {pct}%",
        "overlapSharedCount": "{count} \u53ea\u540c\u540d\u91cd\u4ed3",
        "overlapColCode": "\u4ee3\u7801",
        "overlapColName": "\u80a1\u7968",
        "overlapColWeightA": "A \u6743\u91cd",
        "overlapColWeightB": "B \u6743\u91cd",
        "overlapNoShared": "\u65e0\u540c\u540d\u91cd\u4ed3\u80a1",
        "recentFunds": "\u6700\u8fd1\u5206\u6790",
        "exportOverlap": "\u5bfc\u51fa\u91cd\u5408 CSV",
        "macroIntelTitle": "\u4e2d\u7f8e\u5b8f\u89c2\u60c5\u62a5 \u00b7 \u57fa\u91d1\u5f71\u54cd",
        "macroUpdated": "\u66f4\u65b0\u4e8e {time}",
        "macroFundFocus": "\u672c\u57fa\u91d1\u5173\u6ce8\u8981\u70b9",
        "macroUpcoming": "\u5373\u5c06\u516c\u5e03 \u00b7 \u91cd\u70b9\u5173\u6ce8",
        "macroRecent": "\u6700\u65b0\u7ecf\u6d4e\u6570\u636e",
        "macroHoldingsWatch": "\u91cd\u4ed3\u80a1\u8d22\u62a5\u5173\u6ce8",
        "macroHeadlines": "\u653f\u7b56\u4e0e\u65b0\u95fb\u8981\u70b9",
        "macroDisclaimer": "\u4ee5\u516c\u5f00\u6570\u636e\u4e0e\u6743\u5a01\u65e5\u5386\u4e3a\u4e3b\uff0c\u4e0d\u6784\u6210\u6295\u8d44\u5efa\u8bae\u3002\u5b9e\u65f6\u65b0\u95fb\u8bf7\u4ee5\u5b98\u65b9\u53ca\u6743\u5a01\u5a92\u4f53\u4e3a\u51c6\u3002",
        "macroBiasPositive": "\u504f\u79ef\u6781",
        "macroBiasNeutral": "\u4e2d\u6027",
        "macroBiasCautious": "\u504f\u8c28\u614e",
        "macroRegionUs": "\u7f8e\u56fd",
        "macroRegionCn": "\u4e2d\u56fd",
        "macroHighImp": "\u9ad8\u91cd\u8981",
        "macroForecast": "\u9884\u671f",
        "macroPrevious": "\u524d\u503c",
        "macroColEvent": "\u4e8b\u4ef6",
        "macroColDate": "\u65e5\u671f",
        "macroColActual": "\u516c\u5e03/\u9884\u671f",
        "macroColImpact": "\u5e02\u573a\u542b\u4e49",
        "macroLoading": "\u6b63\u5728\u52a0\u8f7d\u5b8f\u89c2\u6570\u636e\u4e0e\u65b0\u95fb...",
        "macroLoadFailed": "\u5b8f\u89c2\u60c5\u62a5\u52a0\u8f7d\u5931\u8d25\uff0c\u8bf7\u7a0d\u540e\u91cd\u8bd5",
        "macroRefresh": "\u5237\u65b0",
        "macroScheduledTag": "\u5468\u671f\u63a8\u7b97",
        "macroSourceLive": "\u5b9e\u65f6\u6570\u636e",
        "macroSourceOffline": "\u79bb\u7ebf\u6a21\u5f0f",
        "macroReportDate": "\u9884\u8ba1\u62ab\u9732 {date}",
        "dqNavMock": "\u51c0\u503c\u6570\u636e\u4e3a\u6a21\u62df/\u5907\u7528\u6570\u636e\uff0c\u4f30\u503c\u5206\u4f4d\u53ef\u80fd\u4e0d\u51c6",
        "dqHoldingsMock": "\u91cd\u4ed3\u80a1\u4e3a\u6a21\u62df\u6570\u636e\uff0c\u5173\u8054\u677f\u5757\u53ef\u80fd\u4e0d\u51c6",
        "dqValueEstimated": "\u4ef7\u503c\u5c42\u90e8\u5206\u6307\u6807\u4e3a\u4f30\u7b97\u503c\uff0c\u4ec5\u4f9b\u53c2\u8003",
        "dqTitleWarn": "\u6570\u636e\u8d28\u91cf\u63d0\u793a",
        "dqTitleCritical": "\u591a\u9879\u6570\u636e\u4e0d\u53ef\u7528\uff0c\u5206\u6790\u7ed3\u679c\u4ec5\u4f9b\u53c2\u8003",
        "errRefreshFailed": "\u65e5\u6536\u76ca\u5237\u65b0\u5931\u8d25\uff0c\u8bf7\u786e\u8ba4\u540e\u7aef\u5df2\u542f\u52a8",
        "backendOnline": "\u540e\u7aef\u5728\u7ebf",
        "backendOffline": "\u540e\u7aef\u79bb\u7ebf",
        "backendChecking": "\u68c0\u67e5\u4e2d...",
        "backendOfflineHint": "\u540e\u7aef\u672a\u542f\u52a8\uff0c\u8bf7\u5148\u8fd0\u884c start.bat \u6216 backend/run.py",
        "backendOfflineAction": "\u53cc\u51fb\u9875\u5934\u72b6\u6001\u70b9\u91cd\u8fde",
        "alertSettingsTitle": "\u5b8f\u89c2\u63d0\u9192\u4e0e\u90ae\u4ef6",
        "alertSettingsHint": "\u5f00\u542f\u684c\u9762\u901a\u77e5\uff0c\u5728\u975e\u519c/FOMC/Mag7 \u8d22\u62a5\u524d\u63d0\u9192\uff1b\u90ae\u4ef6\u9700\u914d\u7f6e\u540e\u7aef SMTP",
        "alertDesktop": "\u684c\u9762\u63d0\u9192\uff08NFP / FOMC / Mag7\uff09",
        "alertPermGranted": "\u901a\u77e5\u5df2\u6388\u6743",
        "alertPermDenied": "\u901a\u77e5\u88ab\u62d2\u7edd\uff0c\u8bf7\u5728\u6d4f\u89c8\u5668\u8bbe\u7f6e\u4e2d\u5141\u8bb8",
        "alertEnableNotify": "\u5f00\u542f\u901a\u77e5\u6743\u9650",
        "alertDaysBefore": "\u63d0\u524d\u63d0\u9192",
        "alertDay0": "\u5f53\u5929",
        "alertDay1": "1 \u5929",
        "alertDay2": "2 \u5929",
        "alertDay3": "3 \u5929",
        "alertCheckNow": "\u7acb\u5373\u68c0\u67e5",
        "alertChecking": "\u68c0\u67e5\u4e2d...",
        "alertNone": "\u672a\u6765\u51e0\u5929\u6682\u65e0\u5339\u914d\u7684\u5b8f\u89c2\u4e8b\u4ef6",
        "alertEmailTitle": "\u6bcf\u65e5\u5b8f\u89c2\u6458\u8981\u90ae\u4ef6",
        "alertEmailHint": "\u9700\u5728 backend/.env \u914d\u7f6e SMTP\uff08\u53c2\u8003 .env.example\uff09",
        "alertEmailPlaceholder": "your@email.com",
        "alertSendDigest": "\u53d1\u9001\u4eca\u65e5\u6458\u8981",
        "alertSending": "\u53d1\u9001\u4e2d...",
        "alertEmailSent": "\u6458\u8981\u5df2\u53d1\u9001",
        "alertEmailFailed": "\u53d1\u9001\u5931\u8d25\uff0c\u8bf7\u68c0\u67e5 SMTP \u914d\u7f6e",
        "alertSmtpReady": "SMTP \u5df2\u914d\u7f6e\uff0c\u53ef\u53d1\u9001\u6bcf\u65e5\u6458\u8981",
        "alertCheckFailed": "\u63d0\u9192\u68c0\u67e5\u5931\u8d25\uff0c\u8bf7\u786e\u8ba4\u540e\u7aef\u5df2\u542f\u52a8",
        "dismiss": "\u5173\u95ed",
        "macroLoadingSlow": "\u9996\u6b21\u52a0\u8f7d\u9700\u62c9\u53d6\u5916\u90e8\u6570\u636e\uff0c\u53ef\u80fd\u9700 30-90 \u79d2\uff0c\u8bf7\u52ff\u5173\u95ed\u9875\u9762",
        "dqHoldingsQdiiProxy": "QDII \u91cd\u4ed3\u4e0d\u53ef\u7528\uff0c\u5df2\u7528 Mag7 \u4ee3\u7406\u6301\u4ed3\u4f30\u7b97\u91cd\u5408\u5ea6",
        "retry": "\u91cd\u8bd5",
        "exportHoldings": "\u5bfc\u51fa\u6301\u4ed3 CSV",
        "exportAnalysis": "\u5bfc\u51fa\u5206\u6790 JSON",
        "fromCache": "\u7f13\u5b58\u7ed3\u679c\uff08\u540e\u53f0\u66f4\u65b0\u4e2d\uff09",
        "refreshingCache": "\u540e\u53f0\u66f4\u65b0\u4e2d...",
    },
    "categories": {
        "chip": "\u534a\u5bfc\u4f53",
        "tech": "\u79d1\u6280",
        "qdii": "QDII",
        "growth": "\u6210\u957f",
        "theme": "\u4e3b\u9898",
        "utility": "\u7535\u529b",
        "commodity": "\u5927\u5b97",
        "gold": "\u9ec4\u91d1",
        "medical": "\u533b\u7597",
    },
    "gauges": {
        "valuation": "\u4f30\u503c\u65f6\u949f",
        "sentiment": "\u60c5\u7eea\u6e29\u5ea6\u8ba1",
        "trend": "\u8d8b\u52bf\u98ce\u5411\u6807",
    },
    "scores": {
        "value": "\u5927\u5e08\u4ef7\u503c",
        "valuation": "\u4f30\u503c\u5b89\u5168\u8fb9\u9645",
        "trend": "\u8d8b\u52bf\u52a8\u91cf",
        "sentiment": "\u60c5\u7eea\u9006\u5411",
        "news": "\u65b0\u95fb\u50ac\u5316\u5242",
        "risk": "\u98ce\u9669\u63a7\u5236",
    },
    "pyramid": {
        "title": "\u5927\u5e08\u4ef7\u503c\u91d1\u5b57\u5854",
        "subtitle": "\u5df4\u83f2\u7279 \u00b7 \u8292\u683c \u00b7 \u6bb5\u6c38\u5e73 \u2014 \u6218\u7565\u5c42\uff1a\u503c\u4e0d\u503c\u5f97\u4e70\uff1f",
        "scoreUnit": "\u5206",
        "none": "\u65e0",
        "yes": "\u662f",
        "no": "\u5426",
    },
    "action": {
        "title": "Alpha \u667a\u80fd\u884c\u52a8\u6307\u5357",
        "command": "\u884c\u52a8\u6307\u4ee4",
        "confidence": "\u7f6e\u4fe1\u5ea6",
    },
    "levels": {
        "low": "\u504f\u4f4e / \u673a\u4f1a",
        "medium": "\u4e2d\u6027",
        "high": "\u504f\u9ad8 / \u8c28\u614e",
        "extreme": "\u6781\u7aef",
    },
    "detailKeys": {
        "manager": "\u57fa\u91d1\u7ecf\u7406",
        "annual_turnover_pct": "\u5e74\u5316\u6362\u624b\u7387%",
        "cross_sector_chasing": "\u8de8\u754c\u8ffd\u9ad8",
        "avg_cash_conversion": "\u73b0\u91d1\u8f6c\u6362",
        "holdings_evaluated": "\u8bc4\u4f30\u6301\u4ed3\u6570",
        "avg_gross_margin": "\u5e73\u5747\u6bdb\u5229\u7387%",
        "margin_stability_std": "\u6bdb\u5229\u6ce2\u52a8",
        "high_moat": "\u9ad8\u62a4\u57ce\u6cb3",
        "roe_above_15_pct": "ROE>15%\u5360\u6bd4",
        "avg_roe": "\u5e73\u5747ROE%",
        "margin_of_safety_pct": "\u5b89\u5168\u8fb9\u9645%",
        "intrinsic_value_proxy": "\u5185\u5728\u4ef7\u503c",
        "current_nav": "\u5f53\u524d\u51c0\u503c",
        "max_drawdown_pct": "\u6700\u5927\u56de\u6447%",
        "avg_recovery_days": "\u5e73\u5747\u6062\u590d\u5929\u6570",
        "red_flags": "\u98ce\u9669\u6807\u8bb0",
        "veto": "\u4e00\u7968\u5426\u51b3",
    },
    "stressFallback": {
        "liquidity_crush": "2024\u5e74\u521d\u6d41\u52a8\u6027\u8e0f\u8e0f",
        "us_drawdown_20": "\u7f8e\u80a1\u9ad8\u4f4d\u56de\u8c03 20%",
        "chip_crash": "\u82af\u7247\u677f\u5757\u6781\u7aef\u56de\u8c03",
    },
}


def emit_obj(obj, indent=1):
    sp = "  " * indent
    lines = ["{"]
    items = list(obj.items())
    for i, (k, v) in enumerate(items):
        comma = "," if i < len(items) - 1 else ""
        if isinstance(v, dict):
            lines.append(f"{sp}{k}: {emit_obj(v, indent + 1)}{comma}")
        else:
            lines.append(f"{sp}{k}: '{u(v)}'{comma}")
    lines.append("  " * (indent - 1) + "}")
    return "\n".join(lines)


def main():
    out = "export default " + emit_obj(zh) + "\n"
    path = Path(__file__).resolve().parents[1] / "frontend" / "src" / "i18n" / "zh.js"
    path.write_text(out, encoding="utf-8")
    print("OK", path)


if __name__ == "__main__":
    main()
