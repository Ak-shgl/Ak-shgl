# NSE Trading Agent

This project provides a daily analytics and rule-based trading agent for
National Stock Exchange (NSE) equities. It fetches historical data, applies
technical indicators, generates trading signals, and exports daily reports.

## Features

- Fetches daily OHLCV data using `yfinance` with local parquet caching.
- Calculates SMA/EMA, RSI, MACD indicators and generates simple buy/sell/hold signals.
- Produces ranked trade decisions respecting configurable risk parameters.
- Exports analytics CSVs and decision JSON reports for record keeping.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run the agent from the repository root:

```bash
python -m trading_agent --symbols RELIANCE.NS TCS.NS --export --json
```

Options:

- `--symbols`: NSE tickers (default: top banking/tech constituents).
- `--no-cache`: Bypass local cache and pull fresh data.
- `--export`: Write analytics CSVs and decision JSON into `reports/`.
- `--json`: Print machine-readable decision payload.

## Configuration

Key settings reside in `trading_agent/config/settings.py`:

- `DEFAULT_SYMBOLS`
- `INDICATOR_CONFIG`
- `RISK_CONFIG`
- `DATA_FETCH_CONFIG`

Adjust as needed for your watchlist or risk appetite.

## Next Steps

- Integrate with broker APIs (e.g. Zerodha Kite) for order placement.
- Schedule daily runs via cron or cloud functions.
- Enhance strategy using additional indicators or ML-based signals.
