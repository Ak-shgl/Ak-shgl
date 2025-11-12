"""
Example Usage Script
Demonstrates how to use the NSE Trading Agent
"""

from trading_agent import NSETradingAgent
from market_analyzer import MarketAnalyzer
from nse_data_fetcher import NSEDataFetcher


def example_market_analysis():
    """Example: Run daily market analysis"""
    print("\n" + "=" * 80)
    print("EXAMPLE 1: DAILY MARKET ANALYSIS")
    print("=" * 80)

    analyzer = MarketAnalyzer()

    # Analyze specific stocks
    stocks = ['RELIANCE.NS', 'TCS.NS', 'INFY.NS', 'HDFCBANK.NS', 'ICICIBANK.NS']

    print(f"\nAnalyzing {len(stocks)} stocks...")
    report = analyzer.generate_daily_report(stocks)

    # Print formatted report
    analyzer.print_report(report)

    # Save report
    analyzer.save_report(report)


def example_single_stock_analysis():
    """Example: Analyze a single stock"""
    print("\n" + "=" * 80)
    print("EXAMPLE 2: SINGLE STOCK ANALYSIS")
    print("=" * 80)

    analyzer = MarketAnalyzer()

    # Analyze Reliance Industries
    stock = 'RELIANCE.NS'
    print(f"\nAnalyzing {stock}...")

    analysis = analyzer.analyze_stock(stock, period='3mo')

    print(f"\nStock: {analysis['name']} ({analysis['symbol']})")
    print(f"Sector: {analysis['sector']}")
    print(f"Current Price: ₹{analysis['price']:.2f}")
    print(f"Day Change: {analysis['day_change_pct']:+.2f}%")
    print(f"Week Change: {analysis['week_change_pct']:+.2f}%")
    print(f"Month Change: {analysis['month_change_pct']:+.2f}%")
    print(f"\nTrading Signal: {analysis['signal']}")
    print(f"Signal Strength: {analysis['signal_strength']:.1f}%")
    print(f"\nTechnical Indicators:")
    for indicator, value in analysis['indicators'].items():
        print(f"  {indicator}: {value}")


def example_portfolio_tracking():
    """Example: Portfolio tracking"""
    print("\n" + "=" * 80)
    print("EXAMPLE 3: PORTFOLIO TRACKING")
    print("=" * 80)

    # Create agent with initial capital
    agent = NSETradingAgent(initial_capital=100000.0)

    # Print portfolio status
    agent.print_portfolio_status()


def example_trading_cycle():
    """Example: Complete trading cycle"""
    print("\n" + "=" * 80)
    print("EXAMPLE 4: COMPLETE TRADING CYCLE")
    print("=" * 80)

    # Create agent
    agent = NSETradingAgent(initial_capital=100000.0)

    # Run full cycle
    agent.run_full_cycle()


def example_watchlist_monitoring():
    """Example: Monitor specific watchlist"""
    print("\n" + "=" * 80)
    print("EXAMPLE 5: WATCHLIST MONITORING")
    print("=" * 80)

    analyzer = MarketAnalyzer()

    # Define watchlist
    watchlist = ['TCS.NS', 'INFY.NS', 'WIPRO.NS', 'HCLTECH.NS', 'TECHM.NS']

    print(f"\nMonitoring {len(watchlist)} IT sector stocks...")

    analyses = analyzer.get_watchlist_analysis(watchlist)

    print("\nWatchlist Analysis:")
    print("-" * 80)
    for analysis in analyses:
        signal_emoji = "🟢" if analysis['signal'] == 'BUY' else "🔴" if analysis['signal'] == 'SELL' else "⚪"
        print(f"{signal_emoji} {analysis['symbol']:15} | "
              f"Price: ₹{analysis['price']:8.2f} | "
              f"Change: {analysis['day_change_pct']:+6.2f}% | "
              f"Signal: {analysis['signal']:4} ({analysis['signal_strength']:.0f}%)")


def example_market_overview():
    """Example: Get market overview"""
    print("\n" + "=" * 80)
    print("EXAMPLE 6: MARKET OVERVIEW")
    print("=" * 80)

    fetcher = NSEDataFetcher()

    overview = fetcher.get_market_overview()

    print(f"\n{overview['index']} Index")
    print("-" * 80)
    print(f"Current: {overview['current']:.2f}")
    print(f"Previous Close: {overview['previous_close']:.2f}")
    print(f"Change: {overview['change']:+.2f} ({overview['change_pct']:+.2f}%)")
    print(f"High: {overview['high']:.2f}")
    print(f"Low: {overview['low']:.2f}")
    print(f"Volume: {overview['volume']:,.0f}")
    print(f"Timestamp: {overview['timestamp']}")


def main():
    """Run all examples"""
    print("\n" + "=" * 80)
    print("NSE TRADING AGENT - EXAMPLE USAGE")
    print("=" * 80)

    # Uncomment the examples you want to run:

    # Example 1: Market Overview
    example_market_overview()

    # Example 2: Single Stock Analysis
    # example_single_stock_analysis()

    # Example 3: Daily Market Analysis
    # example_market_analysis()

    # Example 4: Watchlist Monitoring
    # example_watchlist_monitoring()

    # Example 5: Portfolio Tracking
    # example_portfolio_tracking()

    # Example 6: Complete Trading Cycle
    # example_trading_cycle()

    print("\n" + "=" * 80)
    print("EXAMPLES COMPLETED")
    print("=" * 80 + "\n")


if __name__ == '__main__':
    main()
