"""
NSE Trading Agent - Main Orchestrator
Automated trading agent for NSE market analysis and trading
"""

import schedule
import time
from datetime import datetime
from typing import List, Dict
import json
import argparse

from nse_data_fetcher import NSEDataFetcher
from technical_indicators import TechnicalIndicators
from trading_strategy import TradingStrategy
from market_analyzer import MarketAnalyzer


class NSETradingAgent:
    """Main trading agent orchestrator"""

    def __init__(self, initial_capital: float = 100000.0, config_file: str = 'config.json'):
        """
        Initialize Trading Agent

        Args:
            initial_capital: Starting capital for trading
            config_file: Configuration file path
        """
        self.initial_capital = initial_capital
        self.config = self.load_config(config_file)

        # Initialize components
        self.data_fetcher = NSEDataFetcher()
        self.market_analyzer = MarketAnalyzer()
        self.trading_strategy = TradingStrategy(
            initial_capital=initial_capital,
            risk_per_trade=self.config.get('risk_per_trade', 0.02)
        )

        # Load saved state if exists
        self.trading_strategy.load_state()

        print("=" * 80)
        print("NSE TRADING AGENT INITIALIZED")
        print("=" * 80)
        print(f"Initial Capital: ₹{initial_capital:,.2f}")
        print(f"Risk Per Trade: {self.config.get('risk_per_trade', 0.02) * 100}%")
        print(f"Watchlist: {len(self.config.get('watchlist', []))} stocks")
        print("=" * 80 + "\n")

    def load_config(self, config_file: str) -> Dict:
        """Load configuration from file"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Config file {config_file} not found. Using defaults.")
            return {
                'risk_per_trade': 0.02,
                'watchlist': [],
                'schedule': {
                    'market_analysis': '09:30',
                    'position_update': '15:00',
                    'report_generation': '16:00'
                }
            }

    def run_daily_analysis(self):
        """Run daily market analysis"""
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Running daily market analysis...")

        # Get watchlist or use default stocks
        stocks = self.config.get('watchlist', [])
        if not stocks:
            stocks = self.data_fetcher.nse_stocks

        # Generate report
        report = self.market_analyzer.generate_daily_report(stocks)

        # Print report
        self.market_analyzer.print_report(report)

        # Save report
        self.market_analyzer.save_report(report)

        return report

    def scan_for_opportunities(self):
        """Scan market for trading opportunities"""
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Scanning for trading opportunities...")

        stocks = self.config.get('watchlist', [])
        if not stocks:
            stocks = self.data_fetcher.nse_stocks

        opportunities = []

        for symbol in stocks:
            # Get stock data
            data = self.data_fetcher.get_stock_data(symbol, period='1mo')

            if data.empty:
                continue

            # Calculate indicators and signals
            tech_indicators = TechnicalIndicators(data)
            signals = tech_indicators.get_signal_summary()

            # Evaluate entry
            trade_recommendation = self.trading_strategy.evaluate_entry(symbol, signals)

            if trade_recommendation:
                opportunities.append(trade_recommendation)
                print(f"Opportunity found: {trade_recommendation['action']} {symbol} @ ₹{trade_recommendation['entry_price']:.2f}")

        return opportunities

    def execute_trades(self, opportunities: List[Dict]):
        """Execute trading opportunities"""
        if not opportunities:
            print("No trading opportunities to execute.")
            return

        print(f"\nExecuting {len(opportunities)} trading opportunities...")

        for trade in opportunities:
            success = self.trading_strategy.open_position(trade)

            if success:
                print(f"✓ Trade executed: {trade['action']} {trade['symbol']}")
            else:
                print(f"✗ Trade failed: {trade['symbol']} (insufficient capital or position limit)")

        # Save state after executing trades
        self.trading_strategy.save_state()

    def update_positions(self):
        """Update all open positions with current prices"""
        open_positions = self.trading_strategy.get_open_positions()

        if not open_positions:
            print("No open positions to update.")
            return

        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Updating {len(open_positions)} open positions...")

        # Get current prices
        current_prices = {}
        for position in open_positions:
            symbol = position['symbol']
            price = self.data_fetcher.get_current_price(symbol)
            if price:
                current_prices[symbol] = price

        # Update positions
        closed = self.trading_strategy.update_positions(current_prices)

        if closed:
            print(f"\n{len(closed)} positions closed:")
            for pos in closed:
                print(f"  {pos['symbol']}: P&L = ₹{pos['final_pnl']:.2f} ({pos['exit_reason']})")

        # Save state after updating
        self.trading_strategy.save_state()

    def print_portfolio_status(self):
        """Print current portfolio status"""
        summary = self.trading_strategy.get_portfolio_summary()

        print("\n" + "=" * 80)
        print("PORTFOLIO STATUS")
        print("=" * 80)
        print(f"Initial Capital:     ₹{summary['initial_capital']:,.2f}")
        print(f"Current Capital:     ₹{summary['current_capital']:,.2f}")
        print(f"Invested Capital:    ₹{summary['invested_capital']:,.2f}")
        print(f"Unrealized P&L:      ₹{summary['unrealized_pnl']:,.2f}")
        print(f"Total Portfolio:     ₹{summary['total_portfolio_value']:,.2f}")
        print(f"Total Return:        ₹{summary['total_return']:,.2f} ({summary['return_pct']:.2f}%)")
        print(f"Open Positions:      {summary['open_positions']}")
        print(f"Total Trades:        {summary['total_trades']}")
        print("=" * 80)

        # Print open positions
        open_positions = self.trading_strategy.get_open_positions()
        if open_positions:
            print("\nOPEN POSITIONS:")
            print("-" * 80)
            for pos in open_positions:
                pnl_pct = (pos['pnl'] / pos['capital_invested']) * 100 if pos['capital_invested'] != 0 else 0
                print(f"{pos['symbol']:12} | {pos['action']:4} | "
                      f"Entry: ₹{pos['entry_price']:8.2f} | "
                      f"Current: ₹{pos['current_price']:8.2f} | "
                      f"P&L: ₹{pos['pnl']:8.2f} ({pnl_pct:+.2f}%)")
            print("-" * 80)

        print()

    def run_full_cycle(self):
        """Run complete trading cycle"""
        print("\n" + "=" * 80)
        print(f"TRADING CYCLE STARTED - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)

        # 1. Run daily analysis
        report = self.run_daily_analysis()

        # 2. Update existing positions
        self.update_positions()

        # 3. Scan for new opportunities
        opportunities = self.scan_for_opportunities()

        # 4. Execute trades (optional, can be manual)
        if self.config.get('auto_trade', False):
            self.execute_trades(opportunities)
        else:
            print(f"\nFound {len(opportunities)} opportunities. Auto-trading is disabled.")
            if opportunities:
                print("Review opportunities and execute manually.")

        # 5. Print portfolio status
        self.print_portfolio_status()

        print("=" * 80)
        print(f"TRADING CYCLE COMPLETED - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80 + "\n")

    def schedule_tasks(self):
        """Schedule automated tasks"""
        config_schedule = self.config.get('schedule', {})

        # Schedule daily analysis
        analysis_time = config_schedule.get('market_analysis', '09:30')
        schedule.every().day.at(analysis_time).do(self.run_daily_analysis)
        print(f"Scheduled daily analysis at {analysis_time}")

        # Schedule position updates
        update_time = config_schedule.get('position_update', '15:00')
        schedule.every().day.at(update_time).do(self.update_positions)
        print(f"Scheduled position updates at {update_time}")

        # Schedule report generation
        report_time = config_schedule.get('report_generation', '16:00')
        schedule.every().day.at(report_time).do(self.print_portfolio_status)
        print(f"Scheduled report generation at {report_time}")

    def run_scheduled(self):
        """Run agent with scheduled tasks"""
        print("\nTrading Agent running with scheduled tasks...")
        print("Press Ctrl+C to stop\n")

        self.schedule_tasks()

        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            print("\nTrading Agent stopped by user.")
            self.trading_strategy.save_state()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='NSE Trading Agent')
    parser.add_argument('--capital', type=float, default=100000.0,
                        help='Initial capital (default: 100000)')
    parser.add_argument('--config', type=str, default='config.json',
                        help='Config file path (default: config.json)')
    parser.add_argument('--mode', type=str, choices=['once', 'scheduled'],
                        default='once', help='Run mode (default: once)')

    args = parser.parse_args()

    # Create trading agent
    agent = NSETradingAgent(initial_capital=args.capital, config_file=args.config)

    if args.mode == 'once':
        # Run once
        agent.run_full_cycle()
    else:
        # Run with scheduling
        agent.run_scheduled()


if __name__ == '__main__':
    main()
