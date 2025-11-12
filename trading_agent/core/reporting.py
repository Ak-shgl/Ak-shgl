"""Reporting utilities for exporting analytics and decisions."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import List

import pandas as pd

from trading_agent.config.settings import REPORT_DIR
from trading_agent.core.agent import TradeDecision
from trading_agent.core.analyzer import AnalyticsResult


def export_decisions(decisions: List[TradeDecision], report_dir: Path = REPORT_DIR) -> Path:
    report_dir.mkdir(exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    file_path = report_dir / f"decisions_{timestamp}.json"

    data = [
        {
            "symbol": d.symbol,
            "action": d.action,
            "confidence": d.confidence,
            "price": d.price,
            "notes": d.notes,
        }
        for d in decisions
    ]

    file_path.write_text(json.dumps(data, indent=2))
    return file_path


def export_analytics(result: AnalyticsResult, report_dir: Path = REPORT_DIR) -> Path:
    report_dir.mkdir(exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d")
    file_path = report_dir / f"analytics_{result.symbol}_{timestamp}.csv"

    result.analytics.to_csv(file_path)
    return file_path


def export_bulk_analytics(results: List[AnalyticsResult], report_dir: Path = REPORT_DIR) -> List[Path]:
    return [export_analytics(result, report_dir=report_dir) for result in results]
