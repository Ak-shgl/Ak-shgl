# NSE Trading Agent - Project Structure

## Overview
A comprehensive automated trading system for NSE market analysis with technical indicators, risk management, and daily reporting.

## Architecture

```
NSE Trading Agent
│
├── Data Layer (nse_data_fetcher.py)
│   └── Fetches real-time & historical data from NSE
│
├── Analysis Layer (technical_indicators.py)
│   └── Calculates 10+ technical indicators
│
├── Strategy Layer (trading_strategy.py)
│   └── Position management & risk control
│
├── Intelligence Layer (market_analyzer.py)
│   └── Market analysis & reporting
│
└── Orchestration Layer (trading_agent.py)
    └── Coordinates all components
```

## File Structure

```
nse-trading-agent/
│
├── Core Modules
│   ├── nse_data_fetcher.py       # Data fetching from NSE
│   ├── technical_indicators.py   # Technical analysis indicators
│   ├── trading_strategy.py       # Trading logic & positions
│   ├── market_analyzer.py        # Market analysis & reports
│   └── trading_agent.py          # Main orchestrator
│
├── Configuration
│   ├── config.json               # User settings
│   └── .gitignore               # Git ignore rules
│
├── Documentation
│   ├── README.md                 # Complete documentation
│   ├── QUICKSTART.md            # Quick start guide
│   └── PROJECT_STRUCTURE.md     # This file
│
├── Scripts
│   ├── example_usage.py         # Usage examples
│   └── install.sh              # Installation script
│
├── Dependencies
│   └── requirements.txt         # Python dependencies
│
└── Generated Files (at runtime)
    ├── portfolio_state.json     # Portfolio state
    └── market_report_*.json     # Analysis reports
```

## Module Details

### 1. nse_data_fetcher.py (156 lines)
**Purpose**: Data acquisition layer

**Key Classes**:
- `NSEDataFetcher`: Main data fetching class

**Key Methods**:
- `get_stock_data()`: Fetch historical OHLCV data
- `get_current_price()`: Get real-time price
- `get_stock_info()`: Get company information
- `get_market_overview()`: Get NIFTY 50 overview
- `get_top_gainers_losers()`: Find top movers

**Dependencies**: yfinance, pandas

---

### 2. technical_indicators.py (238 lines)
**Purpose**: Technical analysis layer

**Key Classes**:
- `TechnicalIndicators`: Calculate indicators

**Key Methods**:
- `calculate_sma()`: Simple Moving Average
- `calculate_ema()`: Exponential Moving Average
- `calculate_rsi()`: Relative Strength Index
- `calculate_macd()`: MACD indicator
- `calculate_bollinger_bands()`: Bollinger Bands
- `calculate_stochastic()`: Stochastic Oscillator
- `calculate_atr()`: Average True Range
- `get_signal_summary()`: Generate trading signals

**Indicators Implemented**:
1. SMA (20, 50, 200)
2. EMA (12, 26)
3. RSI (14)
4. MACD
5. Bollinger Bands
6. Stochastic Oscillator
7. ATR
8. OBV

**Dependencies**: ta, pandas, numpy

---

### 3. trading_strategy.py (276 lines)
**Purpose**: Trading logic & position management

**Key Classes**:
- `TradingStrategy`: Strategy implementation

**Key Methods**:
- `calculate_position_size()`: Risk-based sizing
- `evaluate_entry()`: Entry signal evaluation
- `open_position()`: Open new position
- `update_positions()`: Update with current prices
- `close_position()`: Close position
- `get_portfolio_summary()`: Portfolio stats
- `save_state()` / `load_state()`: State persistence

**Features**:
- Risk management (2% per trade default)
- Position sizing
- Stop loss & target management
- P&L tracking
- Trade history

**Dependencies**: pandas, json

---

### 4. market_analyzer.py (281 lines)
**Purpose**: Market intelligence & reporting

**Key Classes**:
- `MarketAnalyzer`: Analysis engine

**Key Methods**:
- `analyze_stock()`: Comprehensive stock analysis
- `generate_daily_report()`: Full market report
- `print_report()`: Format & display report
- `save_report()`: Save to JSON
- `get_watchlist_analysis()`: Analyze watchlist

**Report Components**:
- Market overview
- Top gainers/losers
- Buy/sell recommendations
- High volume alerts
- Detailed stock analysis

**Dependencies**: All other modules

---

### 5. trading_agent.py (291 lines)
**Purpose**: Main orchestrator

**Key Classes**:
- `NSETradingAgent`: Main agent

**Key Methods**:
- `run_daily_analysis()`: Daily analysis routine
- `scan_for_opportunities()`: Find trades
- `execute_trades()`: Execute positions
- `update_positions()`: Update open positions
- `print_portfolio_status()`: Portfolio display
- `run_full_cycle()`: Complete trading cycle
- `schedule_tasks()`: Setup scheduling

**Modes**:
- `once`: Single execution
- `scheduled`: Automated scheduling

**Dependencies**: All modules, schedule

---

## Data Flow

```
1. Data Acquisition
   NSEDataFetcher → Yahoo Finance API
   ↓
2. Technical Analysis
   TechnicalIndicators → Calculate 10+ indicators
   ↓
3. Signal Generation
   TechnicalIndicators → BUY/SELL/HOLD signals
   ↓
4. Strategy Evaluation
   TradingStrategy → Evaluate entry/exit
   ↓
5. Position Management
   TradingStrategy → Open/Update/Close positions
   ↓
6. Reporting
   MarketAnalyzer → Generate reports
```

## Configuration System

### config.json Structure
```json
{
  "risk_per_trade": 0.02,        // Risk percentage per trade
  "auto_trade": false,            // Auto-execution flag
  "watchlist": [],                // Stocks to monitor
  "schedule": {                   // Scheduling times
    "market_analysis": "09:30",
    "position_update": "15:00",
    "report_generation": "16:00"
  },
  "trading_params": {             // Trading parameters
    "max_positions": 10,
    "max_position_size": 0.2,
    "stop_loss_pct": 0.03,
    "target_pct": 0.06
  }
}
```

## State Management

### portfolio_state.json
```json
{
  "current_capital": 100000.0,
  "positions": [
    {
      "symbol": "TCS.NS",
      "action": "BUY",
      "entry_price": 3500.0,
      "status": "OPEN",
      "pnl": 150.0
    }
  ],
  "trade_history": [],
  "timestamp": "2025-11-12T15:30:00"
}
```

## Signal Generation Logic

### Buy Signal Conditions
- RSI < 30 (Oversold)
- MACD Bullish Crossover
- Price above SMA 20 & 50
- Below Lower Bollinger Band
- Stochastic < 20

### Sell Signal Conditions
- RSI > 70 (Overbought)
- MACD Bearish Crossover
- Price below SMA 20 & 50
- Above Upper Bollinger Band
- Stochastic > 80

### Signal Strength
- Calculated based on number of confirming indicators
- Range: 0-100%
- Threshold: 60% for actionable signals

## Risk Management

### Position Sizing Formula
```
Risk Amount = Capital × Risk %
Position Size = Risk Amount ÷ (Entry Price - Stop Loss)
```

### Risk Controls
1. Max 2% risk per trade
2. Max 20% capital per position
3. Max 10 open positions
4. Automatic stop loss
5. Profit targets

## Performance Metrics

### Tracked Metrics
- Initial Capital
- Current Capital
- Invested Capital
- Unrealized P&L
- Total Portfolio Value
- Return %
- Win Rate (in trade history)
- Number of trades

## Extension Points

### Adding New Indicators
1. Add method to `TechnicalIndicators`
2. Update `calculate_all_indicators()`
3. Add signal logic to `get_signal_summary()`

### Adding New Strategies
1. Create new strategy class
2. Implement `evaluate_entry()` method
3. Integrate in `TradingAgent`

### Adding New Data Sources
1. Create new fetcher class
2. Implement standard interface
3. Update `NSEDataFetcher` to use it

## Dependencies Summary

### Core
- Python 3.8+
- pandas (Data manipulation)
- numpy (Numerical computing)

### Data
- yfinance (Market data)
- nsepython (NSE specific)
- requests (HTTP requests)

### Analysis
- ta (Technical indicators)
- matplotlib (Plotting)
- seaborn (Visualization)

### Utilities
- schedule (Task scheduling)
- python-dotenv (Environment variables)

## Usage Patterns

### Pattern 1: Research Only
```python
analyzer = MarketAnalyzer()
report = analyzer.generate_daily_report()
analyzer.print_report(report)
```

### Pattern 2: Signal Scanning
```python
agent = NSETradingAgent()
opportunities = agent.scan_for_opportunities()
```

### Pattern 3: Full Automation
```python
agent = NSETradingAgent()
agent.run_scheduled()  # Runs continuously
```

## Best Practices

1. **Always test with paper trading first**
2. **Keep auto_trade disabled initially**
3. **Review signals before executing**
4. **Monitor positions regularly**
5. **Maintain proper risk management**
6. **Save state frequently**
7. **Review trade history periodically**

## Future Enhancements

### Planned Features
- Backtesting engine
- Machine learning integration
- Multi-timeframe analysis
- Real-time alerts
- Web dashboard
- Options trading
- News sentiment

### Integration Points
- Broker APIs (Zerodha, Upstox)
- Telegram/Email alerts
- Database storage
- Cloud deployment

## License & Disclaimer

**MIT License** - Free to use and modify

**Trading Disclaimer**: This software is for educational purposes. Trading involves risk. Use at your own discretion.

---

**Version**: 1.0.0
**Last Updated**: November 2025
**Author**: NSE Trading Agent Team
