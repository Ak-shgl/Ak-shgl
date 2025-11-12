# Quick Start Guide - NSE Trading Agent

## Installation (3 minutes)

### Step 1: Install Dependencies

```bash
# Option 1: Use install script (recommended)
bash install.sh

# Option 2: Manual installation
pip install --user -r requirements.txt
```

### Step 2: Verify Installation

```bash
python3 -c "import pandas, yfinance; print('Installation successful!')"
```

## First Run (2 minutes)

### Option 1: Run Example (Recommended for first time)

```bash
python3 example_usage.py
```

This will show you a market overview of NIFTY 50 index without making any trades.

### Option 2: Run Daily Market Analysis

```bash
python3 trading_agent.py --mode once
```

This will:
- Fetch current market data
- Analyze configured stocks
- Generate buy/sell recommendations
- Display portfolio status (if you have positions)

## Configuration (5 minutes)

Edit `config.json`:

```json
{
  "risk_per_trade": 0.02,      // 2% risk per trade
  "auto_trade": false,          // Keep false for manual control
  "watchlist": [                // Add your stocks here
    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS"
  ]
}
```

**Important**: Keep `auto_trade: false` until you're comfortable with the system.

## Understanding the Output

### Market Analysis Report

```
NSE DAILY MARKET ANALYSIS REPORT
Generated: 2025-11-12 15:30:00
================================================================================

MARKET OVERVIEW - NIFTY 50
--------------------------------------------------------------------------------
Current: 19850.25
Change: +125.50 (+0.64%)
High: 19920.00 | Low: 19750.00

TOP GAINERS
--------------------------------------------------------------------------------
1. RELIANCE.NS    | Price: ₹2,450.00 | Change: +3.25%

BUY RECOMMENDATIONS (Strong Signals)
--------------------------------------------------------------------------------
1. TCS.NS - Tata Consultancy Services
   Price: ₹3,500.00 | Change: +1.50%
   Signal Strength: 75.0%
   Indicators: RSI: Neutral, MACD: Bullish Crossover, MA: Bullish
```

### Signal Strength
- **60-70%**: Moderate signal - Consider with caution
- **70-80%**: Strong signal - Good opportunity
- **80-100%**: Very strong signal - High confidence

## Common Use Cases

### 1. Morning Routine (10 minutes daily)

```bash
# Run market analysis
python3 trading_agent.py --mode once

# Review recommendations
# Make trading decisions manually
```

### 2. Monitor Specific Stocks

Edit `example_usage.py` and uncomment `example_watchlist_monitoring()`:

```python
def main():
    example_watchlist_monitoring()
```

Then run:
```bash
python3 example_usage.py
```

### 3. Track Your Portfolio

After entering trades manually, update `portfolio_state.json` or use the agent to track positions:

```bash
python3 trading_agent.py --mode once
```

## Safety First

1. **Paper Trading**: Start without real money, just observe recommendations
2. **Manual Control**: Keep `auto_trade: false` in config
3. **Small Capital**: Start with small amounts when ready
4. **Risk Management**: Never risk more than 2% per trade
5. **Stop Losses**: Always use stop losses

## Next Steps

1. **Day 1-7**: Run analysis daily, observe patterns
2. **Day 8-14**: Compare recommendations with actual market movements
3. **Day 15+**: Consider paper trading with tracked positions
4. **After comfort**: Gradually integrate into your trading workflow

## Common Issues

### No data found for stock
```bash
# Use correct format: SYMBOL.NS
# Correct: RELIANCE.NS
# Wrong: RELIANCE, REL
```

### Installation errors
```bash
# Update pip first
pip install --upgrade pip
# Try again
pip install --user -r requirements.txt
```

### Module not found
```bash
# Make sure you're in the project directory
cd /path/to/nse-trading-agent
python3 trading_agent.py
```

## Getting Help

1. Check `README.md` for detailed documentation
2. Review example scripts in `example_usage.py`
3. Check indicator calculations in `technical_indicators.py`

## Automated Scheduling (Advanced)

Once comfortable, run scheduled mode:

```bash
python3 trading_agent.py --mode scheduled
```

This runs automatically at configured times:
- 09:30 AM - Market analysis
- 03:00 PM - Position updates
- 04:00 PM - Daily report

Press `Ctrl+C` to stop.

## Key Files

- `config.json` - Your settings
- `trading_agent.py` - Main program
- `example_usage.py` - Example scripts
- `portfolio_state.json` - Your positions (auto-generated)
- `market_report_*.json` - Analysis reports (auto-generated)

## Remember

This is a **tool to assist your trading decisions**, not a replacement for:
- Your own research
- Risk management
- Market knowledge
- Financial discipline

**Never blindly follow any trading signal. Always do your own analysis.**

---

Good luck and trade responsibly!
