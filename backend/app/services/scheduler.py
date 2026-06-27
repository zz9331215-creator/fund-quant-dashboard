"""Background daily macro digest email scheduler."""

from __future__ import annotations

import logging
import threading
import time
from datetime import datetime

from app.config import DIGEST_EMAIL_HOUR, DIGEST_EMAIL_TO, DIGEST_FUND_CODE, DIGEST_LANG
from app.services.email_service import smtp_configured
from app.services.macro_digest import send_daily_digest_email

logger = logging.getLogger(__name__)

_last_sent_date: str | None = None
_started = False


def _maybe_send_digest() -> None:
    global _last_sent_date
    if not smtp_configured() or not DIGEST_EMAIL_TO.strip():
        return
    now = datetime.now()
    if now.hour != DIGEST_EMAIL_HOUR:
        return
    today = now.strftime("%Y-%m-%d")
    if _last_sent_date == today:
        return
    result = send_daily_digest_email(
        DIGEST_EMAIL_TO.strip(),
        DIGEST_FUND_CODE.strip() or "008282",
        DIGEST_LANG if DIGEST_LANG in ("zh", "en") else "zh",
        None,
    )
    if result.get("ok"):
        _last_sent_date = today
        logger.info("Daily digest sent to %s", DIGEST_EMAIL_TO)
    else:
        logger.warning("Daily digest failed: %s", result.get("error"))


def _loop() -> None:
    while True:
        try:
            _maybe_send_digest()
        except Exception as exc:
            logger.exception("Digest scheduler error: %s", exc)
        time.sleep(60)


def start_digest_scheduler() -> None:
    global _started
    if _started:
        return
    _started = True
    if not smtp_configured() or not DIGEST_EMAIL_TO.strip():
        logger.info("Digest scheduler idle (SMTP or DIGEST_EMAIL_TO not configured)")
        return
    thread = threading.Thread(target=_loop, daemon=True, name="digest-scheduler")
    thread.start()
    logger.info("Digest scheduler started for hour %s", DIGEST_EMAIL_HOUR)
