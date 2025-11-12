"""Simple rule-based trading agent for NSE equities."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import pandas as pd

from trading_agent.config.settings import RISK_CONFIG
from trading_agent.core.analyzer import AnalyticsResult


@dataclass
class TradeDecision:
    symbol: str
    action: str
    confidence: float
    price: float
    notes: str


class TradingAgent:
    """Generates trading decisions based on analytics signals."""

    def __init__(self, risk_config: Dict | None = None):
        self.config = risk_config or RISK_CONFIG

    def generate_decisions(self, analytics_results: List[AnalyticsResult]) -> List[TradeDecision]:
        decisions: List[TradeDecision] = []
        capital_per_trade = self.config["capital"] * self.config["risk_per_trade"]

        for result in analytics_results:
            latest = result.latest_row()

            if latest.empty:
                continue

            signal = latest.get("signal", 0)
            price = latest.get("Close", float("nan"))
            rsi_values = latest.filter(like="rsi_")
            rsi_val = rsi_values.iloc[0] if not rsi_values.empty else float("nan")

            if signal == 1:
                confidence = self._compute_confidence(latest)
                quantity = max(int(capital_per_trade // price), 1)
                decisions.append(
                    TradeDecision(
                        symbol=result.symbol,
                        action="BUY",
                        confidence=confidence,
                        price=price,
                        notes=f"Bullish trend with RSI={rsi_val:.2f}",
                    )
                )
            elif signal == -1:
                confidence = self._compute_confidence(latest)
                decisions.append(
                    TradeDecision(
                        symbol=result.symbol,
                        action="SELL",
                        confidence=confidence,
                        price=price,
                        notes=f"Bearish trend with RSI={rsi_val:.2f}",
                    )
                )
            else:
                decisions.append(
                    TradeDecision(
                        symbol=result.symbol,
                        action="HOLD",
                        confidence=0.2,
                        price=price,
                        notes="No clear signal",
                    )
                )

        decisions.sort(key=lambda d: d.confidence, reverse=True)
        return decisions[: self.config["max_positions"]]

    @staticmethod
    def _compute_confidence(latest: pd.Series) -> float:
        macd = latest.get("macd", 0)
        signal_line = latest.get("signal", 0)
        histogram = latest.get("histogram", 0)

        confidence = 0.5
        confidence += 0.1 if macd - signal_line > 0 else -0.1
        confidence += 0.1 if histogram > 0 else -0.1

        rsi_values = latest.filter(like="rsi_")
        if not rsi_values.empty:
            rsi = rsi_values.iloc[0]
            if rsi < 30 or rsi > 70:
                confidence += 0.1
        return max(0.0, min(1.0, confidence))
