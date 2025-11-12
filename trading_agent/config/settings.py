"""Configuration settings for Trading Agent project."""

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR.parent / "reports"

DATA_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)


DEFAULT_SYMBOLS = [
    "RELIANCE.NS",
    "TCS.NS",
    "HDFCBANK.NS",
    "INFY.NS",
    "ICICIBANK.NS",
]


INDICATOR_CONFIG = {
    "sma_windows": [20, 50, 200],
    "ema_windows": [12, 26],
    "rsi_window": 14,
    "macd": {
        "fast": 12,
        "slow": 26,
        "signal": 9,
    },
}


RISK_CONFIG = {
    "capital": 1_000_000,
    "max_positions": 5,
    "risk_per_trade": 0.02,
    "stop_loss_pct": 0.03,
    "take_profit_pct": 0.06,
}


DATA_FETCH_CONFIG = {
    "interval": "1d",
    "period": "1y",
    "prepost": False,
}
