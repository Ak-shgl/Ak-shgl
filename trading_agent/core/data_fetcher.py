"""Module responsible for fetching and caching market data."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict

import pandas as pd
import yfinance as yf

from trading_agent.config.settings import DATA_DIR, DATA_FETCH_CONFIG


@dataclass
class SymbolData:
    symbol: str
    last_updated: datetime
    data: pd.DataFrame


class MarketDataFetcher:
    """Fetches market data from yfinance and caches it locally."""

    def __init__(self, cache_dir: Path = DATA_DIR):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(exist_ok=True)

    def fetch(self, symbol: str) -> SymbolData:
        ticker = yf.Ticker(symbol)
        history = ticker.history(**DATA_FETCH_CONFIG)

        if history.empty:
            raise ValueError(f"No data fetched for {symbol}")

        history.index = pd.to_datetime(history.index)
        history.sort_index(inplace=True)

        timestamp = datetime.utcnow()

        self._cache_data(symbol, history)

        return SymbolData(symbol=symbol, last_updated=timestamp, data=history)

    def load_cached(self, symbol: str) -> SymbolData | None:
        file_path = self.cache_dir / f"{symbol.replace('.', '_')}.parquet"
        if not file_path.exists():
            return None

        data = pd.read_parquet(file_path)
        last_updated = datetime.fromtimestamp(file_path.stat().st_mtime)
        return SymbolData(symbol=symbol, last_updated=last_updated, data=data)

    def fetch_bulk(self, symbols: list[str], use_cache: bool = True) -> Dict[str, SymbolData]:
        result: Dict[str, SymbolData] = {}
        for symbol in symbols:
            cached = self.load_cached(symbol) if use_cache else None
            if cached is not None:
                result[symbol] = cached
                continue
            result[symbol] = self.fetch(symbol)
        return result

    def _cache_data(self, symbol: str, data: pd.DataFrame) -> None:
        file_path = self.cache_dir / f"{symbol.replace('.', '_')}.parquet"
        data.to_parquet(file_path)
