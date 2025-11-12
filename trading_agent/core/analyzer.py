"""Generate enriched market analytics including indicators and signals."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import pandas as pd

from trading_agent.config.settings import INDICATOR_CONFIG
from trading_agent.core.indicators import compute_ema, compute_macd, compute_rsi, compute_sma


@dataclass
class AnalyticsResult:
    symbol: str
    analytics: pd.DataFrame

    def latest_row(self) -> pd.Series:
        return self.analytics.dropna().iloc[-1]


class MarketAnalyzer:
    """Applies indicator calculations and derives trading signals."""

    def __init__(self, indicator_config: Dict | None = None):
        self.config = indicator_config or INDICATOR_CONFIG

    def enrich(self, symbol: str, price_data: pd.DataFrame) -> AnalyticsResult:
        df = price_data.copy()

        close = df["Close"]

        for window in self.config.get("sma_windows", []):
            df[f"sma_{window}"] = compute_sma(close, window)

        for window in self.config.get("ema_windows", []):
            df[f"ema_{window}"] = compute_ema(close, window)

        rsi_window = self.config.get("rsi_window", 14)
        df[f"rsi_{rsi_window}"] = compute_rsi(close, rsi_window)

        macd_cfg = self.config.get("macd", {})
        macd_df = compute_macd(
            close,
            macd_cfg.get("fast", 12),
            macd_cfg.get("slow", 26),
            macd_cfg.get("signal", 9),
        )
        df = df.join(macd_df)

        df["signal"] = self._generate_signal(df)

        return AnalyticsResult(symbol=symbol, analytics=df)

    def batch_enrich(self, data_map: Dict[str, pd.DataFrame]) -> List[AnalyticsResult]:
        return [self.enrich(symbol, df) for symbol, df in data_map.items()]

    @staticmethod
    def _generate_signal(df: pd.DataFrame) -> pd.Series:
        latest_close = df["Close"]
        ema_fast = df.get("ema_12")
        ema_slow = df.get("ema_26")
        rsi = df.filter(like="rsi_").iloc[:, 0]
        macd = df.get("macd")
        signal_line = df.get("signal")

        signal = pd.Series(index=df.index, dtype="float64")

        bullish = (ema_fast > ema_slow) & (macd > signal_line) & (rsi < 70)
        bearish = (ema_fast < ema_slow) & (macd < signal_line) & (rsi > 30)

        signal[bullish] = 1
        signal[bearish] = -1
        signal[(~bullish) & (~bearish)] = 0

        return signal
