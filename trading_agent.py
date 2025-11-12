"""
Trading Agent Module
Main trading logic and decision making
"""

import pandas as pd
import json
from datetime import datetime
from typing import Dict, List
from nse_data_fetcher import NSEDataFetcher
from technical_indicators import TechnicalIndicators


class TradingAgent:
    """Main trading agent for NSE market analysis"""
    
    def __init__(self):
        self.fetcher = NSEDataFetcher()
        self.indicators = TechnicalIndicators()
        self.watchlist = self.fetcher.get_nse_top_stocks()
    
    def analyze_stock(self, symbol: str, period: str = '3mo') -> Dict:
        """
        Perform comprehensive analysis on a stock
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE.NS')
            period: Analysis period
        
        Returns:
            Dictionary with analysis results
        """
        # Fetch data
        df = self.fetcher.fetch_stock_data(symbol, period)
        
        if df is None or df.empty:
            return {
                'symbol': symbol,
                'error': 'Unable to fetch data',
                'timestamp': datetime.now().isoformat()
            }
        
        # Add technical indicators
        df_with_indicators = self.indicators.add_all_indicators(df)
        
        # Get signals
        signals = self.indicators.get_indicator_signals(df_with_indicators)
        
        # Calculate overall recommendation
        recommendation = self._calculate_recommendation(signals)
        
        # Get stock info
        info = self.fetcher.get_stock_info(symbol)
        
        # Prepare analysis result
        analysis = {
            'symbol': symbol,
            'name': info.get('name', 'N/A') if info else 'N/A',
            'timestamp': datetime.now().isoformat(),
            'current_price': signals.get('price', 0),
            'recommendation': recommendation,
            'signals': signals,
            'info': info,
            'price_data': {
                'open': round(df_with_indicators['Open'].iloc[-1], 2),
                'high': round(df_with_indicators['High'].iloc[-1], 2),
                'low': round(df_with_indicators['Low'].iloc[-1], 2),
                'close': round(df_with_indicators['Close'].iloc[-1], 2),
                'volume': int(df_with_indicators['Volume'].iloc[-1]),
            },
            'performance': {
                '1_day': self._calculate_return(df_with_indicators, 1),
                '1_week': self._calculate_return(df_with_indicators, 5),
                '1_month': self._calculate_return(df_with_indicators, 20),
            }
        }
        
        return analysis
    
    def _calculate_recommendation(self, signals: Dict) -> Dict:
        """
        Calculate overall trading recommendation based on signals
        
        Returns:
            Dictionary with recommendation and confidence
        """
        if 'indicators' not in signals:
            return {'action': 'HOLD', 'confidence': 0, 'reason': 'Insufficient data'}
        
        indicators = signals['indicators']
        buy_signals = 0
        sell_signals = 0
        total_signals = 0
        
        reasons = []
        
        for indicator_name, indicator_data in indicators.items():
            if 'action' not in indicator_data:
                continue
            
            action = indicator_data['action']
            total_signals += 1
            
            if action == 'BUY':
                buy_signals += 1
                reasons.append(f"{indicator_name}: {indicator_data.get('signal', 'Buy signal')}")
            elif action == 'SELL':
                sell_signals += 1
                reasons.append(f"{indicator_name}: {indicator_data.get('signal', 'Sell signal')}")
        
        if total_signals == 0:
            return {'action': 'HOLD', 'confidence': 0, 'reason': 'No clear signals'}
        
        # Calculate confidence
        buy_ratio = buy_signals / total_signals
        sell_ratio = sell_signals / total_signals
        
        if buy_ratio >= 0.6:
            action = 'BUY'
            confidence = int(buy_ratio * 100)
        elif sell_ratio >= 0.6:
            action = 'SELL'
            confidence = int(sell_ratio * 100)
        else:
            action = 'HOLD'
            confidence = int((1 - abs(buy_ratio - sell_ratio)) * 100)
        
        return {
            'action': action,
            'confidence': confidence,
            'buy_signals': buy_signals,
            'sell_signals': sell_signals,
            'total_signals': total_signals,
            'reasons': reasons[:3]  # Top 3 reasons
        }
    
    def _calculate_return(self, df: pd.DataFrame, periods: int) -> float:
        """Calculate return over specified periods"""
        if len(df) < periods + 1:
            return 0.0
        
        current_price = df['Close'].iloc[-1]
        past_price = df['Close'].iloc[-(periods + 1)]
        
        return round(((current_price - past_price) / past_price) * 100, 2)
    
    def analyze_market(self) -> Dict:
        """
        Analyze entire market (watchlist)
        
        Returns:
            Dictionary with market analysis
        """
        market_analysis = {
            'timestamp': datetime.now().isoformat(),
            'total_stocks': len(self.watchlist),
            'stocks': [],
            'summary': {
                'strong_buy': 0,
                'buy': 0,
                'hold': 0,
                'sell': 0,
                'strong_sell': 0
            }
        }
        
        for symbol in self.watchlist:
            try:
                analysis = self.analyze_stock(symbol, period='3mo')
                
                if 'error' not in analysis:
                    # Simplified stock data for market overview
                    stock_summary = {
                        'symbol': symbol,
                        'name': analysis.get('name', 'N/A'),
                        'price': analysis.get('current_price', 0),
                        'recommendation': analysis['recommendation']['action'],
                        'confidence': analysis['recommendation']['confidence'],
                        'performance_1d': analysis['performance']['1_day'],
                        'performance_1w': analysis['performance']['1_week'],
                        'performance_1m': analysis['performance']['1_month'],
                    }
                    
                    market_analysis['stocks'].append(stock_summary)
                    
                    # Update summary
                    action = analysis['recommendation']['action']
                    confidence = analysis['recommendation']['confidence']
                    
                    if action == 'BUY':
                        if confidence >= 80:
                            market_analysis['summary']['strong_buy'] += 1
                        else:
                            market_analysis['summary']['buy'] += 1
                    elif action == 'SELL':
                        if confidence >= 80:
                            market_analysis['summary']['strong_sell'] += 1
                        else:
                            market_analysis['summary']['sell'] += 1
                    else:
                        market_analysis['summary']['hold'] += 1
                
            except Exception as e:
                print(f"Error analyzing {symbol}: {str(e)}")
                continue
        
        return market_analysis
    
    def generate_daily_report(self) -> Dict:
        """
        Generate comprehensive daily market report
        
        Returns:
            Dictionary with daily report
        """
        print("Generating daily market report...")
        
        # Get market overview
        overview = self.fetcher.fetch_market_overview()
        
        # Analyze market
        analysis = self.analyze_market()
        
        # Combine into report
        report = {
            'date': datetime.now().strftime('%Y-%m-%d'),
            'timestamp': datetime.now().isoformat(),
            'market_overview': overview,
            'detailed_analysis': analysis,
            'top_opportunities': self._find_top_opportunities(analysis),
        }
        
        # Save report
        self._save_report(report)
        
        return report
    
    def _find_top_opportunities(self, analysis: Dict) -> Dict:
        """Find top trading opportunities"""
        stocks = analysis.get('stocks', [])
        
        # Sort by confidence
        buy_opportunities = [s for s in stocks if s['recommendation'] == 'BUY']
        buy_opportunities.sort(key=lambda x: x['confidence'], reverse=True)
        
        sell_opportunities = [s for s in stocks if s['recommendation'] == 'SELL']
        sell_opportunities.sort(key=lambda x: x['confidence'], reverse=True)
        
        return {
            'top_buys': buy_opportunities[:5],
            'top_sells': sell_opportunities[:5],
        }
    
    def _save_report(self, report: Dict):
        """Save report to file"""
        filename = f"reports/daily_report_{datetime.now().strftime('%Y%m%d')}.json"
        
        try:
            import os
            os.makedirs('reports', exist_ok=True)
            
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2)
            
            print(f"Report saved to {filename}")
        except Exception as e:
            print(f"Error saving report: {str(e)}")


if __name__ == "__main__":
    # Test the trading agent
    agent = TradingAgent()
    
    print("Analyzing RELIANCE...")
    analysis = agent.analyze_stock('RELIANCE.NS')
    print(json.dumps(analysis, indent=2))
    
    print("\n" + "="*50)
    print("Generating daily report...")
    report = agent.generate_daily_report()
    print(f"\nReport generated with {len(report['detailed_analysis']['stocks'])} stocks analyzed")
    print(f"Summary: {report['detailed_analysis']['summary']}")
