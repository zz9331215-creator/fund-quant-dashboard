"""Application configuration."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

try:
    from dotenv import load_dotenv

    load_dotenv(BASE_DIR / ".env")
except ImportError:
    pass

CACHE_DIR = BASE_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)

# Optional SMTP for daily macro digest emails
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
SMTP_FROM = os.getenv("SMTP_FROM", SMTP_USER)
SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "true").lower() in ("1", "true", "yes")

DIGEST_EMAIL_TO = os.getenv("DIGEST_EMAIL_TO", "")
DIGEST_EMAIL_HOUR = int(os.getenv("DIGEST_EMAIL_HOUR", "8"))
DIGEST_FUND_CODE = os.getenv("DIGEST_FUND_CODE", "008282")
DIGEST_LANG = os.getenv("DIGEST_LANG", "zh")

# Scoring weights for final alpha score
WEIGHTS = {
    "value": 0.30,      # Buffett/Munger/Duan layer
    "valuation": 0.20,  # PE/PB percentile
    "trend": 0.15,      # Momentum & crowding
    "sentiment": 0.15,  # Fear & greed
    "news": 0.10,       # Macro catalysts
    "risk": 0.10,       # Stress / invert panel
}
