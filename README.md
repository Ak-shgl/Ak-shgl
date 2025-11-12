# NSE Trading Agent

An automated trading agent for analyzing and trading in the National Stock Exchange (NSE) market with daily market analysis capabilities.

## Features

- **Real-time Market Data**: Fetches live and historical data from NSE using Yahoo Finance
- **Technical Analysis**: Implements 10+ technical indicators including:
  - Moving Averages (SMA, EMA)
  - RSI (Relative Strength Index)
  - MACD (Moving Average Convergence Divergence)
  - Bollinger Bands
  - Stochastic Oscillator
  - ATR (Average True Range)
  - OBV (On-Balance Volume)

- **Trading Strategy Engine**:
  - Automated position management
  - Risk-based position sizing
  - Stop loss and target management
  - Portfolio tracking and P&L calculation

- **Daily Market Analysis**:
  - Market overview with Nifty 50 index
  - Top gainers and losers
  - Buy/Sell recommendations based on technical signals
  - High volume stock alerts
  - Comprehensive stock analysis reports

- **Automated Scheduling**:
  - Schedule daily market analysis
  - Automatic position updates
  - Periodic portfolio reporting

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Configure the agent:

Edit `config.json` to customize:
- Risk per trade
- Watchlist stocks
- Auto-trading settings
- Schedule times

## Usage

### Run Single Analysis Cycle

```bash
python trading_agent.py --mode once
```

This will:
1. Analyze market conditions
2. Update open positions
3. Scan for trading opportunities
4. Display portfolio status

### Run with Automated Scheduling

```bash
python trading_agent.py --mode scheduled
```

This will run the agent continuously with scheduled tasks:
- 09:30 - Daily market analysis
- 15:00 - Position updates
- 16:00 - Portfolio report generation

### Custom Parameters

```bash
# Set initial capital
python trading_agent.py --capital 500000

# Use custom config file
python trading_agent.py --config my_config.json
```

## Configuration

### config.json

```json
{
  "risk_per_trade": 0.02,        // Risk 2% per trade
  "auto_trade": false,            // Manual approval for trades
  "watchlist": [                  // Stocks to monitor
    "RELIANCE.NS",
    "TCS.NS",
    "HDFCBANK.NS"
  ],
  "schedule": {
    "market_analysis": "09:30",
    "position_update": "15:00",
    "report_generation": "16:00"
  },
  "trading_params": {
    "max_positions": 10,          // Maximum open positions
    "max_position_size": 0.2,     // Max 20% per position
    "stop_loss_pct": 0.03,        // 3% stop loss
    "target_pct": 0.06            // 6% profit target
  }
}
```

## Modules

### 1. nse_data_fetcher.py
Handles data fetching from NSE market:
- Historical OHLCV data
- Real-time price updates
- Stock information
- Market overview
- Top gainers/losers

### 2. technical_indicators.py
Implements technical analysis indicators:
- All major indicators
- Signal generation
- Indicator-based recommendations

### 3. trading_strategy.py
Trading strategy and position management:
- Position sizing based on risk
- Entry/exit logic
- Stop loss and target management
- Portfolio tracking
- P&L calculation

### 4. market_analyzer.py
Market analysis and reporting:
- Comprehensive stock analysis
- Daily market reports
- Watchlist monitoring
- Signal strength calculation

### 5. trading_agent.py
Main orchestrator:
- Coordinates all modules
- Executes trading cycles
- Manages scheduling
- Portfolio management

## Example Usage

### Analyze Single Stock

```python
from market_analyzer import MarketAnalyzer

analyzer = MarketAnalyzer()
analysis = analyzer.analyze_stock('RELIANCE.NS')
print(analysis)
```

### Generate Daily Report

```python
from market_analyzer import MarketAnalyzer

analyzer = MarketAnalyzer()
report = analyzer.generate_daily_report()
analyzer.print_report(report)
```

### Manual Trading

```python
from trading_strategy import TradingStrategy
from technical_indicators import TechnicalIndicators
from nse_data_fetcher import NSEDataFetcher

# Initialize
strategy = TradingStrategy(initial_capital=100000)
fetcher = NSEDataFetcher()

# Get data and signals
data = fetcher.get_stock_data('TCS.NS')
indicators = TechnicalIndicators(data)
signals = indicators.get_signal_summary()

# Evaluate trade
trade = strategy.evaluate_entry('TCS.NS', signals)
if trade:
    strategy.open_position(trade)
```

## Output Files

- `market_report_YYYYMMDD_HHMMSS.json`: Daily market analysis reports
- `portfolio_state.json`: Current portfolio state (positions, capital, history)

## Risk Management

The agent implements robust risk management:

1. **Position Sizing**: Based on account risk percentage
2. **Stop Loss**: Automatic stop loss on all positions
3. **Position Limits**: Maximum number and size of positions
4. **Capital Preservation**: Never risk more than configured percentage

## Safety Features

- **Auto-trade disabled by default**: Requires manual approval
- **Position state persistence**: Saves state after each operation
- **Error handling**: Graceful handling of data fetch failures
- **Logging**: Comprehensive operation logging

## Disclaimer

This trading agent is for educational and research purposes only.

**IMPORTANT**:
- Trading in financial markets involves substantial risk
- Past performance does not guarantee future results
- This is not financial advice
- Always do your own research
- Only trade with capital you can afford to lose
- Consider consulting with a financial advisor

The authors are not responsible for any financial losses incurred through the use of this software.

## Stock Symbol Format

NSE stocks should use Yahoo Finance format:
- Add `.NS` suffix for NSE stocks
- Example: `RELIANCE.NS`, `TCS.NS`, `INFY.NS`

## Market Hours

NSE trading hours (Indian Standard Time):
- Pre-market: 9:00 AM - 9:15 AM
- Normal trading: 9:15 AM - 3:30 PM
- Post-market: 3:40 PM - 4:00 PM

Schedule your analysis accordingly.

## Troubleshooting

### No data found for stock
- Verify stock symbol format (should end with .NS)
- Check internet connection
- Verify stock is actively trading

### Installation issues
```bash
# Update pip
pip install --upgrade pip

# Install dependencies individually if needed
pip install pandas numpy yfinance requests python-dotenv ta matplotlib seaborn schedule
```

### Permission errors
```bash
# Use virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation
- Review code comments

## Roadmap

Future enhancements:
- [ ] Backtesting engine
- [ ] Machine learning integration
- [ ] Multi-timeframe analysis
- [ ] Options trading support
- [ ] Real-time alerts (email/SMS)
- [ ] Web dashboard
- [ ] Multiple exchange support
- [ ] Advanced order types
- [ ] News sentiment analysis

## Version History

### v1.0.0 (Current)
- Initial release
- Basic trading agent functionality
- Technical analysis indicators
- Daily market analysis
- Position management
- Risk management features

---

**Happy Trading! Remember to trade responsibly.**
