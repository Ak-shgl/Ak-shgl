"""CLI entrypoint for running trading analytics."""

from __future__ import annotations

import argparse
import json
from typing import List

from trading_agent.config.settings import DEFAULT_SYMBOLS
from trading_agent.core.agent import TradingAgent
from trading_agent.core.analyzer import MarketAnalyzer
from trading_agent.core.data_fetcher import MarketDataFetcher
from trading_agent.core.reporting import export_bulk_analytics, export_decisions


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Daily NSE trading analytics agent")
    parser.add_argument(
        "--symbols",
        nargs="*",
        default=DEFAULT_SYMBOLS,
        help="List of NSE symbols (e.g. RELIANCE.NS)",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Fetch fresh data even if cache exists",
    )
    parser.add_argument(
        "--export",
        action="store_true",
        help="Export analytics and decisions to reports directory",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print JSON output of decisions",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    fetcher = MarketDataFetcher()
    analyzer = MarketAnalyzer()
    agent = TradingAgent()

    data_map = fetcher.fetch_bulk(args.symbols, use_cache=not args.no_cache)

    analytics_results = [analyzer.enrich(symbol, data.data) for symbol, data in data_map.items()]
    decisions = agent.generate_decisions(analytics_results)

    if args.export:
        export_bulk_analytics(analytics_results)
        export_path = export_decisions(decisions)
        print(f"Exported reports to {export_path.parent}")

    if args.json:
        print(json.dumps([d.__dict__ for d in decisions], indent=2, default=str))
    else:
        _print_pretty(decisions)


def _print_pretty(decisions) -> None:
    if not decisions:
        print("No decisions generated.")
        return

    print("\nDaily Trading Decisions")
    print("=======================")
    for decision in decisions:
        print(f"Symbol     : {decision.symbol}")
        print(f"Action     : {decision.action}")
        print(f"Confidence : {decision.confidence:.2f}")
        print(f"Price      : {decision.price:.2f}")
        print(f"Notes      : {decision.notes}")
        print("-----------------------")


if __name__ == "__main__":
    main()
