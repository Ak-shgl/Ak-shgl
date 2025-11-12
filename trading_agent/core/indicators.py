"""Technical indicator calculations using pandas."""

from __future__ import annotations

import pandas as pd


def compute_sma(data: pd.Series, window: int) -> pd.Series:
    return data.rolling(window=window, min_periods=window).mean()


def compute_ema(data: pd.Series, window: int) -> pd.Series:
    return data.ewm(span=window, adjust=False).mean()


def compute_rsi(data: pd.Series, window: int = 14) -> pd.Series:
    delta = data.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / window, min_periods=window, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / window, min_periods=window, adjust=False).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def compute_macd(data: pd.Series, fast: int, slow: int, signal: int) -> pd.DataFrame:
    ema_fast = compute_ema(data, fast)
    ema_slow = compute_ema(data, slow)
    macd = ema_fast - ema_slow
    signal_line = compute_ema(macd, signal)
    histogram = macd - signal_line
    return pd.DataFrame({
        "macd": macd,
        "signal": signal_line,
        "histogram": histogram,
    })
