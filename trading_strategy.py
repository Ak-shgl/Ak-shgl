"""
Trading Strategy Engine
Implements trading strategies and position management
"""

import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime
import json


class TradingStrategy:
    """Trading strategy implementation"""

    def __init__(self, initial_capital: float = 100000.0, risk_per_trade: float = 0.02):
        """
        Initialize trading strategy

        Args:
            initial_capital: Starting capital amount
            risk_per_trade: Risk percentage per trade (0.02 = 2%)
        """
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.risk_per_trade = risk_per_trade
        self.positions = []
        self.trade_history = []

    def calculate_position_size(self, entry_price: float, stop_loss: float) -> int:
        """
        Calculate position size based on risk management

        Args:
            entry_price: Entry price for the trade
            stop_loss: Stop loss price

        Returns:
            Number of shares to trade
        """
        risk_amount = self.current_capital * self.risk_per_trade
        price_risk = abs(entry_price - stop_loss)

        if price_risk == 0:
            return 0

        position_size = int(risk_amount / price_risk)
        return position_size

    def evaluate_entry(self, symbol: str, signal_data: Dict) -> Optional[Dict]:
        """
        Evaluate if entry conditions are met

        Args:
            symbol: Stock symbol
            signal_data: Signal data from technical indicators

        Returns:
            Trade recommendation or None
        """
        signal = signal_data.get('signal', 'HOLD')
        strength = signal_data.get('strength', 0)
        price = signal_data.get('price', 0)

        if signal == 'HOLD' or strength < 60:
            return None

        # Check if already in position
        if any(p['symbol'] == symbol and p['status'] == 'OPEN' for p in self.positions):
            return None

        # Calculate stop loss and target based on signal
        if signal == 'BUY':
            stop_loss = price * 0.97  # 3% stop loss
            target = price * 1.06  # 6% target (2:1 R:R)
            position_size = self.calculate_position_size(price, stop_loss)

            return {
                'action': 'BUY',
                'symbol': symbol,
                'entry_price': price,
                'stop_loss': stop_loss,
                'target': target,
                'position_size': position_size,
                'strength': strength,
                'timestamp': datetime.now().isoformat()
            }

        elif signal == 'SELL':
            # For sell signals, we'll use short selling or exit logic
            stop_loss = price * 1.03  # 3% stop loss for short
            target = price * 0.94  # 6% target for short
            position_size = self.calculate_position_size(price, stop_loss)

            return {
                'action': 'SELL',
                'symbol': symbol,
                'entry_price': price,
                'stop_loss': stop_loss,
                'target': target,
                'position_size': position_size,
                'strength': strength,
                'timestamp': datetime.now().isoformat()
            }

        return None

    def open_position(self, trade: Dict) -> bool:
        """
        Open a new trading position

        Args:
            trade: Trade details

        Returns:
            True if position opened successfully
        """
        if not trade or trade['position_size'] == 0:
            return False

        capital_required = trade['entry_price'] * trade['position_size']

        if capital_required > self.current_capital * 0.2:  # Max 20% per position
            trade['position_size'] = int((self.current_capital * 0.2) / trade['entry_price'])
            capital_required = trade['entry_price'] * trade['position_size']

        if capital_required > self.current_capital:
            return False

        position = {
            'symbol': trade['symbol'],
            'action': trade['action'],
            'entry_price': trade['entry_price'],
            'current_price': trade['entry_price'],
            'stop_loss': trade['stop_loss'],
            'target': trade['target'],
            'position_size': trade['position_size'],
            'capital_invested': capital_required,
            'status': 'OPEN',
            'entry_time': trade['timestamp'],
            'pnl': 0
        }

        self.positions.append(position)
        self.current_capital -= capital_required

        print(f"Position opened: {trade['action']} {trade['position_size']} shares of {trade['symbol']} @ {trade['entry_price']:.2f}")

        return True

    def update_positions(self, current_prices: Dict[str, float]) -> List[Dict]:
        """
        Update open positions with current prices

        Args:
            current_prices: Dictionary of symbol -> current price

        Returns:
            List of positions that were closed
        """
        closed_positions = []

        for position in self.positions:
            if position['status'] != 'OPEN':
                continue

            symbol = position['symbol']
            if symbol not in current_prices:
                continue

            current_price = current_prices[symbol]
            position['current_price'] = current_price

            # Calculate P&L
            if position['action'] == 'BUY':
                pnl = (current_price - position['entry_price']) * position['position_size']
                position['pnl'] = pnl

                # Check stop loss
                if current_price <= position['stop_loss']:
                    self.close_position(position, current_price, 'STOP_LOSS')
                    closed_positions.append(position)
                # Check target
                elif current_price >= position['target']:
                    self.close_position(position, current_price, 'TARGET')
                    closed_positions.append(position)

            elif position['action'] == 'SELL':
                pnl = (position['entry_price'] - current_price) * position['position_size']
                position['pnl'] = pnl

                # Check stop loss for short
                if current_price >= position['stop_loss']:
                    self.close_position(position, current_price, 'STOP_LOSS')
                    closed_positions.append(position)
                # Check target for short
                elif current_price <= position['target']:
                    self.close_position(position, current_price, 'TARGET')
                    closed_positions.append(position)

        return closed_positions

    def close_position(self, position: Dict, exit_price: float, reason: str):
        """Close a position and update capital"""
        position['status'] = 'CLOSED'
        position['exit_price'] = exit_price
        position['exit_time'] = datetime.now().isoformat()
        position['exit_reason'] = reason

        # Calculate final P&L
        if position['action'] == 'BUY':
            pnl = (exit_price - position['entry_price']) * position['position_size']
        else:
            pnl = (position['entry_price'] - exit_price) * position['position_size']

        position['final_pnl'] = pnl

        # Return capital
        exit_value = exit_price * position['position_size']
        self.current_capital += exit_value

        # Add to trade history
        self.trade_history.append(position.copy())

        print(f"Position closed: {position['symbol']} @ {exit_price:.2f} | P&L: {pnl:.2f} | Reason: {reason}")

    def get_portfolio_summary(self) -> Dict:
        """Get current portfolio summary"""
        open_positions = [p for p in self.positions if p['status'] == 'OPEN']

        total_invested = sum(p['capital_invested'] for p in open_positions)
        total_pnl = sum(p.get('pnl', 0) for p in open_positions)

        # Calculate total portfolio value
        portfolio_value = self.current_capital + total_invested + total_pnl

        return {
            'initial_capital': self.initial_capital,
            'current_capital': self.current_capital,
            'invested_capital': total_invested,
            'unrealized_pnl': total_pnl,
            'total_portfolio_value': portfolio_value,
            'total_return': portfolio_value - self.initial_capital,
            'return_pct': ((portfolio_value - self.initial_capital) / self.initial_capital) * 100,
            'open_positions': len(open_positions),
            'total_trades': len(self.trade_history)
        }

    def get_open_positions(self) -> List[Dict]:
        """Get list of open positions"""
        return [p for p in self.positions if p['status'] == 'OPEN']

    def get_trade_history(self) -> List[Dict]:
        """Get trade history"""
        return self.trade_history

    def save_state(self, filename: str = 'portfolio_state.json'):
        """Save portfolio state to file"""
        state = {
            'current_capital': self.current_capital,
            'positions': self.positions,
            'trade_history': self.trade_history,
            'timestamp': datetime.now().isoformat()
        }

        with open(filename, 'w') as f:
            json.dump(state, f, indent=2)

        print(f"Portfolio state saved to {filename}")

    def load_state(self, filename: str = 'portfolio_state.json'):
        """Load portfolio state from file"""
        try:
            with open(filename, 'r') as f:
                state = json.load(f)

            self.current_capital = state.get('current_capital', self.initial_capital)
            self.positions = state.get('positions', [])
            self.trade_history = state.get('trade_history', [])

            print(f"Portfolio state loaded from {filename}")
            return True
        except FileNotFoundError:
            print(f"No saved state found at {filename}")
            return False
