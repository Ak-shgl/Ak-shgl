"""
Market Analyzer Module
Generates daily market analysis reports
"""

from datetime import datetime, timedelta
from typing import Dict, List
import pandas as pd
from nse_data_fetcher import NSEDataFetcher
from technical_indicators import TechnicalIndicators
import json


class MarketAnalyzer:
    """Analyze NSE market and generate reports"""

    def __init__(self):
        self.data_fetcher = NSEDataFetcher()

    def analyze_stock(self, symbol: str, period: str = '3mo') -> Dict:
        """
        Perform comprehensive analysis on a stock

        Args:
            symbol: Stock symbol
            period: Historical data period

        Returns:
            Analysis results dictionary
        """
        # Fetch data
        data = self.data_fetcher.get_stock_data(symbol, period=period)

        if data.empty:
            return {'symbol': symbol, 'error': 'No data available'}

        # Get stock info
        info = self.data_fetcher.get_stock_info(symbol)

        # Calculate technical indicators
        tech_indicators = TechnicalIndicators(data)
        signals = tech_indicators.get_signal_summary()

        # Calculate price changes
        latest_price = data['Close'].iloc[-1]
        prev_close = data['Close'].iloc[-2] if len(data) > 1 else latest_price

        day_change = latest_price - prev_close
        day_change_pct = (day_change / prev_close) * 100 if prev_close != 0 else 0

        # Calculate week and month changes
        week_ago_price = data['Close'].iloc[-5] if len(data) >= 5 else latest_price
        month_ago_price = data['Close'].iloc[-20] if len(data) >= 20 else latest_price

        week_change_pct = ((latest_price - week_ago_price) / week_ago_price) * 100 if week_ago_price != 0 else 0
        month_change_pct = ((latest_price - month_ago_price) / month_ago_price) * 100 if month_ago_price != 0 else 0

        # Volume analysis
        avg_volume = data['Volume'].mean()
        latest_volume = data['Volume'].iloc[-1]
        volume_ratio = (latest_volume / avg_volume) if avg_volume != 0 else 0

        # Volatility
        returns = data['Close'].pct_change()
        volatility = returns.std() * (252 ** 0.5)  # Annualized volatility

        return {
            'symbol': symbol,
            'name': info.get('name', symbol),
            'sector': info.get('sector', 'N/A'),
            'price': latest_price,
            'day_change': day_change,
            'day_change_pct': day_change_pct,
            'week_change_pct': week_change_pct,
            'month_change_pct': month_change_pct,
            'volume': latest_volume,
            'avg_volume': avg_volume,
            'volume_ratio': volume_ratio,
            'volatility': volatility,
            '52_week_high': info.get('52WeekHigh', 0),
            '52_week_low': info.get('52WeekLow', 0),
            'market_cap': info.get('marketCap', 0),
            'pe_ratio': info.get('pe_ratio', 0),
            'signal': signals['signal'],
            'signal_strength': signals['strength'],
            'indicators': signals['indicators'],
            'detailed_signals': signals.get('detailed_signals', [])
        }

    def generate_daily_report(self, stocks: List[str] = None) -> Dict:
        """
        Generate daily market analysis report

        Args:
            stocks: List of stock symbols to analyze

        Returns:
            Complete market report
        """
        if stocks is None:
            stocks = self.data_fetcher.nse_stocks

        print(f"\nGenerating daily market report for {len(stocks)} stocks...")
        print("=" * 80)

        # Market overview
        market_overview = self.data_fetcher.get_market_overview()

        # Analyze all stocks
        stock_analyses = []
        buy_recommendations = []
        sell_recommendations = []
        high_volume_stocks = []

        for symbol in stocks:
            print(f"Analyzing {symbol}...", end=' ')
            analysis = self.analyze_stock(symbol)

            if 'error' not in analysis:
                stock_analyses.append(analysis)

                # Categorize stocks
                if analysis['signal'] == 'BUY' and analysis['signal_strength'] >= 60:
                    buy_recommendations.append(analysis)
                elif analysis['signal'] == 'SELL' and analysis['signal_strength'] >= 60:
                    sell_recommendations.append(analysis)

                if analysis['volume_ratio'] > 2.0:  # Volume > 2x average
                    high_volume_stocks.append(analysis)

                print("✓")
            else:
                print("✗")

        # Get top gainers and losers
        gainers_losers = self.data_fetcher.get_top_gainers_losers(stocks)

        # Sort recommendations by strength
        buy_recommendations.sort(key=lambda x: x['signal_strength'], reverse=True)
        sell_recommendations.sort(key=lambda x: x['signal_strength'], reverse=True)
        high_volume_stocks.sort(key=lambda x: x['volume_ratio'], reverse=True)

        report = {
            'report_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'market_overview': market_overview,
            'total_stocks_analyzed': len(stock_analyses),
            'top_gainers': gainers_losers.get('gainers', [])[:5],
            'top_losers': gainers_losers.get('losers', [])[:5],
            'buy_recommendations': buy_recommendations[:10],
            'sell_recommendations': sell_recommendations[:10],
            'high_volume_stocks': high_volume_stocks[:10],
            'stock_analyses': stock_analyses
        }

        return report

    def print_report(self, report: Dict):
        """Print formatted report to console"""
        print("\n" + "=" * 80)
        print(f"NSE DAILY MARKET ANALYSIS REPORT")
        print(f"Generated: {report['report_date']}")
        print("=" * 80)

        # Market Overview
        market = report.get('market_overview', {})
        if market:
            print(f"\nMARKET OVERVIEW - {market.get('index', 'NIFTY 50')}")
            print("-" * 80)
            print(f"Current: {market.get('current', 0):.2f}")
            print(f"Change: {market.get('change', 0):.2f} ({market.get('change_pct', 0):.2f}%)")
            print(f"High: {market.get('high', 0):.2f} | Low: {market.get('low', 0):.2f}")
            print(f"Volume: {market.get('volume', 0):,.0f}")

        # Top Gainers
        print("\nTOP GAINERS")
        print("-" * 80)
        for i, gainer in enumerate(report.get('top_gainers', [])[:5], 1):
            print(f"{i}. {gainer['symbol']:15} | Price: ₹{gainer['current_price']:8.2f} | "
                  f"Change: {gainer['change_pct']:6.2f}% | Volume: {gainer['volume']:,.0f}")

        # Top Losers
        print("\nTOP LOSERS")
        print("-" * 80)
        for i, loser in enumerate(report.get('top_losers', [])[:5], 1):
            print(f"{i}. {loser['symbol']:15} | Price: ₹{loser['current_price']:8.2f} | "
                  f"Change: {loser['change_pct']:6.2f}% | Volume: {loser['volume']:,.0f}")

        # Buy Recommendations
        print("\nBUY RECOMMENDATIONS (Strong Signals)")
        print("-" * 80)
        buy_recs = report.get('buy_recommendations', [])
        if buy_recs:
            for i, stock in enumerate(buy_recs[:10], 1):
                print(f"\n{i}. {stock['symbol']} - {stock['name']}")
                print(f"   Price: ₹{stock['price']:.2f} | Change: {stock['day_change_pct']:+.2f}%")
                print(f"   Signal Strength: {stock['signal_strength']:.1f}%")
                print(f"   Volume: {stock['volume']:,.0f} ({stock['volume_ratio']:.2f}x avg)")
                print(f"   Indicators: {', '.join([f'{k}: {v}' for k, v in stock['indicators'].items()])}")
        else:
            print("No strong buy signals found.")

        # Sell Recommendations
        print("\nSELL RECOMMENDATIONS (Strong Signals)")
        print("-" * 80)
        sell_recs = report.get('sell_recommendations', [])
        if sell_recs:
            for i, stock in enumerate(sell_recs[:10], 1):
                print(f"\n{i}. {stock['symbol']} - {stock['name']}")
                print(f"   Price: ₹{stock['price']:.2f} | Change: {stock['day_change_pct']:+.2f}%")
                print(f"   Signal Strength: {stock['signal_strength']:.1f}%")
                print(f"   Volume: {stock['volume']:,.0f} ({stock['volume_ratio']:.2f}x avg)")
                print(f"   Indicators: {', '.join([f'{k}: {v}' for k, v in stock['indicators'].items()])}")
        else:
            print("No strong sell signals found.")

        # High Volume Stocks
        print("\nHIGH VOLUME ACTIVITY")
        print("-" * 80)
        high_vol = report.get('high_volume_stocks', [])
        if high_vol:
            for i, stock in enumerate(high_vol[:5], 1):
                print(f"{i}. {stock['symbol']:15} | Volume: {stock['volume']:,.0f} "
                      f"({stock['volume_ratio']:.2f}x avg) | Price: ₹{stock['price']:.2f} "
                      f"({stock['day_change_pct']:+.2f}%)")
        else:
            print("No unusual volume activity detected.")

        print("\n" + "=" * 80)
        print(f"Total Stocks Analyzed: {report['total_stocks_analyzed']}")
        print("=" * 80 + "\n")

    def save_report(self, report: Dict, filename: str = None):
        """Save report to JSON file"""
        if filename is None:
            filename = f"market_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)

        print(f"Report saved to {filename}")

    def get_watchlist_analysis(self, watchlist: List[str]) -> List[Dict]:
        """Analyze specific watchlist stocks"""
        analyses = []

        for symbol in watchlist:
            analysis = self.analyze_stock(symbol)
            if 'error' not in analysis:
                analyses.append(analysis)

        return analyses
