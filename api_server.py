"""
FastAPI Server for Trading Agent
Provides REST API endpoints for the frontend
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional
import uvicorn
from datetime import datetime
import json
import os

from trading_agent import TradingAgent
from nse_data_fetcher import NSEDataFetcher
from technical_indicators import TechnicalIndicators

# Initialize FastAPI app
app = FastAPI(
    title="NSE Trading Agent API",
    description="API for NSE market analysis and trading signals",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize trading agent
agent = TradingAgent()
fetcher = NSEDataFetcher()


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "NSE Trading Agent API",
        "version": "1.0.0",
        "endpoints": {
            "market_overview": "/api/market/overview",
            "stock_analysis": "/api/stock/{symbol}",
            "daily_report": "/api/report/daily",
            "watchlist": "/api/watchlist",
            "stock_data": "/api/stock/{symbol}/data"
        }
    }


@app.get("/api/market/overview")
async def get_market_overview():
    """Get market overview with top stocks"""
    try:
        overview = fetcher.fetch_market_overview()
        return JSONResponse(content=overview)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stock/{symbol}")
async def analyze_stock(symbol: str, period: Optional[str] = "3mo"):
    """
    Analyze a specific stock
    
    Args:
        symbol: Stock symbol (e.g., RELIANCE.NS)
        period: Analysis period (default: 3mo)
    """
    try:
        # Add .NS suffix if not present
        if not symbol.endswith('.NS'):
            symbol = f"{symbol}.NS"
        
        analysis = agent.analyze_stock(symbol, period)
        
        if 'error' in analysis:
            raise HTTPException(status_code=404, detail=analysis['error'])
        
        return JSONResponse(content=analysis)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stock/{symbol}/data")
async def get_stock_data(symbol: str, period: Optional[str] = "3mo"):
    """
    Get raw stock data with technical indicators
    
    Args:
        symbol: Stock symbol
        period: Data period
    """
    try:
        # Add .NS suffix if not present
        if not symbol.endswith('.NS'):
            symbol = f"{symbol}.NS"
        
        df = fetcher.fetch_stock_data(symbol, period)
        
        if df is None or df.empty:
            raise HTTPException(status_code=404, detail="No data found for symbol")
        
        # Add technical indicators
        df_with_indicators = TechnicalIndicators.add_all_indicators(df)
        
        # Convert to JSON-serializable format
        data = {
            'symbol': symbol,
            'period': period,
            'data': df_with_indicators.reset_index().to_dict(orient='records')
        }
        
        # Convert timestamps to strings
        for record in data['data']:
            if 'Date' in record:
                record['Date'] = str(record['Date'])
        
        return JSONResponse(content=data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/market/analysis")
async def get_market_analysis():
    """Get comprehensive market analysis"""
    try:
        analysis = agent.analyze_market()
        return JSONResponse(content=analysis)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/report/daily")
async def get_daily_report():
    """Get or generate daily report"""
    try:
        # Check if today's report exists
        today = datetime.now().strftime('%Y%m%d')
        report_file = f"reports/daily_report_{today}.json"
        
        if os.path.exists(report_file):
            with open(report_file, 'r') as f:
                report = json.load(f)
        else:
            # Generate new report
            report = agent.generate_daily_report()
        
        return JSONResponse(content=report)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/report/generate")
async def generate_daily_report():
    """Force generate a new daily report"""
    try:
        report = agent.generate_daily_report()
        return JSONResponse(content=report)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/watchlist")
async def get_watchlist():
    """Get current watchlist"""
    try:
        watchlist = agent.watchlist
        stocks = []
        
        for symbol in watchlist:
            info = fetcher.get_stock_info(symbol)
            if info:
                stocks.append({
                    'symbol': symbol,
                    'name': info.get('name', 'N/A'),
                    'sector': info.get('sector', 'N/A'),
                })
        
        return JSONResponse(content={'watchlist': stocks})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stock/{symbol}/signals")
async def get_stock_signals(symbol: str):
    """Get trading signals for a stock"""
    try:
        # Add .NS suffix if not present
        if not symbol.endswith('.NS'):
            symbol = f"{symbol}.NS"
        
        df = fetcher.fetch_stock_data(symbol, period='3mo')
        
        if df is None or df.empty:
            raise HTTPException(status_code=404, detail="No data found for symbol")
        
        df_with_indicators = TechnicalIndicators.add_all_indicators(df)
        signals = TechnicalIndicators.get_indicator_signals(df_with_indicators)
        
        return JSONResponse(content=signals)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/opportunities")
async def get_opportunities():
    """Get top trading opportunities"""
    try:
        analysis = agent.analyze_market()
        opportunities = agent._find_top_opportunities(analysis)
        return JSONResponse(content=opportunities)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    print("Starting NSE Trading Agent API Server...")
    print("API Documentation: http://localhost:8000/docs")
    print("API Base URL: http://localhost:8000")
    
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
