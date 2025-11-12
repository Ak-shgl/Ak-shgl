"""
NSE Data Fetcher Module
Fetches real-time and historical data from NSE
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import requests
from typing import Dict, List, Optional
import json


class NSEDataFetcher:
    """Fetch data from NSE market"""

    def __init__(self):
        self.nse_stocks = [
            'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS',
            'ICICIBANK.NS', 'HINDUNILVR.NS', 'BHARTIARTL.NS',
            'SBIN.NS', 'KOTAKBANK.NS', 'LT.NS', 'WIPRO.NS',
            'AXISBANK.NS', 'ITC.NS', 'ASIANPAINT.NS', 'MARUTI.NS'
        ]
        self.nifty50 = '^NSEI'

    def get_stock_data(self, symbol: str, period: str = '1mo', interval: str = '1d') -> pd.DataFrame:
        """
        Fetch stock data from Yahoo Finance

        Args:
            symbol: Stock symbol (e.g., 'RELIANCE.NS')
            period: Data period ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max')
            interval: Data interval ('1m', '2m', '5m', '15m', '30m', '60m', '90m', '1d', '5d', '1wk', '1mo', '3mo')

        Returns:
            DataFrame with OHLCV data
        """
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)

            if df.empty:
                print(f"No data found for {symbol}")
                return pd.DataFrame()

            return df
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return pd.DataFrame()

    def get_nifty50_data(self, period: str = '1mo') -> pd.DataFrame:
        """Get Nifty 50 index data"""
        return self.get_stock_data(self.nifty50, period=period)

    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price of a stock"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period='1d')
            if not data.empty:
                return data['Close'].iloc[-1]
            return None
        except Exception as e:
            print(f"Error fetching current price for {symbol}: {e}")
            return None

    def get_stock_info(self, symbol: str) -> Dict:
        """Get detailed stock information"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            return {
                'symbol': symbol,
                'name': info.get('longName', 'N/A'),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'marketCap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'dividend_yield': info.get('dividendYield', 0),
                '52WeekHigh': info.get('fiftyTwoWeekHigh', 0),
                '52WeekLow': info.get('fiftyTwoWeekLow', 0),
                'beta': info.get('beta', 0)
            }
        except Exception as e:
            print(f"Error fetching info for {symbol}: {e}")
            return {}

    def get_top_gainers_losers(self, stocks: List[str] = None) -> Dict[str, List[Dict]]:
        """Get top gainers and losers from stock list"""
        if stocks is None:
            stocks = self.nse_stocks

        performance = []

        for symbol in stocks:
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period='2d')

                if len(hist) >= 2:
                    prev_close = hist['Close'].iloc[-2]
                    curr_close = hist['Close'].iloc[-1]
                    change_pct = ((curr_close - prev_close) / prev_close) * 100

                    performance.append({
                        'symbol': symbol,
                        'current_price': curr_close,
                        'change_pct': change_pct,
                        'volume': hist['Volume'].iloc[-1]
                    })
            except Exception as e:
                print(f"Error processing {symbol}: {e}")
                continue

        # Sort by performance
        performance.sort(key=lambda x: x['change_pct'], reverse=True)

        return {
            'gainers': performance[:5],
            'losers': performance[-5:]
        }

    def get_market_overview(self) -> Dict:
        """Get overall market overview"""
        try:
            nifty = yf.Ticker(self.nifty50)
            hist = nifty.history(period='2d')

            if len(hist) >= 2:
                prev_close = hist['Close'].iloc[-2]
                curr_close = hist['Close'].iloc[-1]
                change = curr_close - prev_close
                change_pct = (change / prev_close) * 100

                return {
                    'index': 'NIFTY 50',
                    'current': curr_close,
                    'previous_close': prev_close,
                    'change': change,
                    'change_pct': change_pct,
                    'high': hist['High'].iloc[-1],
                    'low': hist['Low'].iloc[-1],
                    'volume': hist['Volume'].iloc[-1],
                    'timestamp': hist.index[-1].strftime('%Y-%m-%d %H:%M:%S')
                }

            return {}
        except Exception as e:
            print(f"Error fetching market overview: {e}")
            return {}
