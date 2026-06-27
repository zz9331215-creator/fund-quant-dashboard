"""Daily macro digest and alert payloads."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from app.i18n import t
from app.services.macro_calendar import alerts_within_days, calendar_events_for_watch, upcoming_mag7_earnings
from app.services.macro_intel import build_macro_intel
from app.services.email_service import send_email, smtp_configured


def get_macro_alerts(days_ahead: int = 3, lang: str = "zh") -> dict[str, Any]:
    lang = lang if lang in ("zh", "en") else "zh"
    days_ahead = max(1, min(days_ahead, 14))
    alerts = alerts_within_days(days_ahead, lang)
    return {
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "days_ahead": days_ahead,
        "alerts": alerts,
        "mag7_upcoming": upcoming_mag7_earnings(7),
    }


def build_daily_digest(
    fund_code: str,
    lang: str = "zh",
    portfolio_funds: list[dict] | None = None,
) -> dict[str, Any]:
    lang = lang if lang in ("zh", "en") else "zh"
    intel = build_macro_intel(fund_code, lang, portfolio_funds=portfolio_funds, use_cache=True)
    alerts = alerts_within_days(7, lang)
    mag7 = upcoming_mag7_earnings(7)

    subject = t("macro_digest_subject", lang, fund=fund_code, date=datetime.now().strftime("%Y-%m-%d"))

    lines = [
        t("macro_digest_header", lang),
        "",
        t("macro_digest_outlook", lang, summary=intel.get("outlook", {}).get("summary", "")),
        t("macro_digest_bias", lang, bias=t(f"macro_bias_{intel.get('outlook', {}).get('bias', 'neutral')}", lang)),
        "",
        t("macro_digest_alerts_header", lang),
    ]
    if alerts:
        for a in alerts[:12]:
            lines.append(f"- [{a['date']}] {a['title']}: {a['body']}")
    else:
        lines.append(t("macro_digest_no_alerts", lang))

    lines.extend(["", t("macro_digest_mag7_header", lang)])
    if mag7:
        for m in mag7[:7]:
            lines.append(f"- {m['ticker']} {m['stock_name']}: {m['date']} ({m.get('quarter', '')})")
    else:
        lines.append(t("macro_digest_no_mag7", lang))

    if intel.get("recent_releases"):
        lines.extend(["", t("macro_digest_recent_header", lang)])
        for r in intel["recent_releases"][:5]:
            lines.append(f"- {r.get('title', '')} {r.get('date', '')}: {r.get('impact', '')}")

    lines.extend(["", t("macro_disclaimer", lang)])
    text = "\n".join(lines)

    html = f"""<html><body>
<h2>{t('macro_digest_header', lang)}</h2>
<p><b>{t('macro_digest_outlook', lang, summary=intel.get('outlook', {}).get('summary', ''))}</b></p>
<p>{t('macro_digest_bias', lang, bias=t(f"macro_bias_{intel.get('outlook', {}).get('bias', 'neutral')}", lang))}</p>
<h3>{t('macro_digest_alerts_header', lang)}</h3>
<ul>{''.join(f"<li><b>{a['date']}</b> {a['title']}: {a['body']}</li>" for a in alerts[:12]) or f"<li>{t('macro_digest_no_alerts', lang)}</li>"}</ul>
<h3>{t('macro_digest_mag7_header', lang)}</h3>
<ul>{''.join(f"<li><b>{m['ticker']}</b> {m['stock_name']} - {m['date']} ({m.get('quarter', '')})</li>" for m in mag7[:7]) or f"<li>{t('macro_digest_no_mag7', lang)}</li>"}</ul>
<p><small>{t('macro_disclaimer', lang)}</small></p>
</body></html>"""

    return {
        "subject": subject,
        "text": text,
        "html": html,
        "intel": intel,
        "alerts": alerts,
        "mag7_upcoming": mag7,
        "smtp_configured": smtp_configured(),
    }


def send_daily_digest_email(
    to_email: str,
    fund_code: str,
    lang: str = "zh",
    portfolio_funds: list[dict] | None = None,
) -> dict[str, Any]:
    digest = build_daily_digest(fund_code, lang, portfolio_funds)
    result = send_email(to_email, digest["subject"], digest["text"], digest["html"])
    return {**result, "subject": digest["subject"]}
