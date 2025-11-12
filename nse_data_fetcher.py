"""
NSE Data Fetcher Module
Fetches stock data from NSE using yfinance
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json


class NSEDataFetcher:
    """Fetches and manages NSE stock data"""
    
    # Popular NSE stocks with .NS suffix for yfinance
    NSE_STOCKS = [
        'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ICICIBANK.NS',
        'HINDUNILVR.NS', 'ITC.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'KOTAKBANK.NS',
        'LT.NS', 'AXISBANK.NS', 'ASIANPAINT.NS', 'MARUTI.NS', 'TITAN.NS',
        'SUNPHARMA.NS', 'ULTRACEMCO.NS', 'BAJFINANCE.NS', 'NESTLEIND.NS', 'WIPRO.NS'
    ]
    
    def __init__(self):
        self.cache = {}
    
    def fetch_stock_data(self, symbol: str, period: str = '3mo', interval: str = '1d') -> Optional[pd.DataFrame]:
        """
        Fetch stock data for a given symbol
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE.NS')
            period: Data period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
        
        Returns:
            DataFrame with OHLCV data
        """
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            
            if df.empty:
                print(f"No data found for {symbol}")
                return None
            
            # Add symbol column
            df['Symbol'] = symbol
            
            return df
        except Exception as e:
            print(f"Error fetching data for {symbol}: {str(e)}")
            return None
    
    def fetch_multiple_stocks(self, symbols: List[str], period: str = '3mo') -> Dict[str, pd.DataFrame]:
        """
        Fetch data for multiple stocks
        
        Args:
            symbols: List of stock symbols
            period: Data period
        
        Returns:
            Dictionary mapping symbols to DataFrames
        """
        data = {}
        for symbol in symbols:
            df = self.fetch_stock_data(symbol, period)
            if df is not None:
                data[symbol] = df
        return data
    
    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price for a stock"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period='1d', interval='1m')
            if not data.empty:
                return data['Close'].iloc[-1]
            return None
        except Exception as e:
            print(f"Error getting current price for {symbol}: {str(e)}")
            return None
    
    def get_stock_info(self, symbol: str) -> Optional[Dict]:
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
                'week_52_high': info.get('fiftyTwoWeekHigh', 0),
                'week_52_low': info.get('fiftyTwoWeekLow', 0),
            }
        except Exception as e:
            print(f"Error getting info for {symbol}: {str(e)}")
            return None
    
    def get_nse_top_stocks(self) -> List[str]:
        """Get list of top NSE stocks"""
        return self.NSE_STOCKS
    
    def fetch_market_overview(self) -> Dict:
        """Fetch overview of top NSE stocks"""
        overview = {
            'timestamp': datetime.now().isoformat(),
            'stocks': []
        }
        
        for symbol in self.NSE_STOCKS[:10]:  # Top 10 stocks
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period='5d')
                
                if not hist.empty:
                    current_price = hist['Close'].iloc[-1]
                    prev_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
                    change = current_price - prev_close
                    change_percent = (change / prev_close) * 100
                    
                    overview['stocks'].append({
                        'symbol': symbol,
                        'name': symbol.replace('.NS', ''),
                        'price': round(current_price, 2),
                        'change': round(change, 2),
                        'change_percent': round(change_percent, 2),
                        'volume': int(hist['Volume'].iloc[-1])
                    })
            except Exception as e:
                print(f"Error processing {symbol}: {str(e)}")
                continue
        
        return overview


if __name__ == "__main__":
    # Test the fetcher
    fetcher = NSEDataFetcher()
    
    print("Fetching market overview...")
    overview = fetcher.fetch_market_overview()
    print(json.dumps(overview, indent=2))
    
    print("\nFetching RELIANCE data...")
    df = fetcher.fetch_stock_data('RELIANCE.NS', period='1mo')
    if df is not None:
        print(df.tail())
