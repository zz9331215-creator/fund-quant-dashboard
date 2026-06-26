"""Application configuration."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = BASE_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)

# Scoring weights for final alpha score
WEIGHTS = {
    "value": 0.30,      # Buffett/Munger/Duan layer
    "valuation": 0.20,  # PE/PB percentile
    "trend": 0.15,      # Momentum & crowding
    "sentiment": 0.15,  # Fear & greed
    "news": 0.10,       # Macro catalysts
    "risk": 0.10,       # Stress / invert panel
}
