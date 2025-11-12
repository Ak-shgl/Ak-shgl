"""
Technical Indicators Module
Calculates various technical indicators for stock analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple


class TechnicalIndicators:
    """Calculate technical indicators for stock analysis"""
    
    @staticmethod
    def calculate_sma(data: pd.DataFrame, period: int = 20, column: str = 'Close') -> pd.Series:
        """Calculate Simple Moving Average"""
        return data[column].rolling(window=period).mean()
    
    @staticmethod
    def calculate_ema(data: pd.DataFrame, period: int = 20, column: str = 'Close') -> pd.Series:
        """Calculate Exponential Moving Average"""
        return data[column].ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def calculate_rsi(data: pd.DataFrame, period: int = 14, column: str = 'Close') -> pd.Series:
        """
        Calculate Relative Strength Index (RSI)
        RSI > 70: Overbought
        RSI < 30: Oversold
        """
        delta = data[column].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def calculate_macd(data: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9, column: str = 'Close') -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        Calculate MACD (Moving Average Convergence Divergence)
        Returns: (MACD line, Signal line, Histogram)
        """
        ema_fast = data[column].ewm(span=fast, adjust=False).mean()
        ema_slow = data[column].ewm(span=slow, adjust=False).mean()
        
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram
    
    @staticmethod
    def calculate_bollinger_bands(data: pd.DataFrame, period: int = 20, std_dev: int = 2, column: str = 'Close') -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        Calculate Bollinger Bands
        Returns: (Upper band, Middle band, Lower band)
        """
        middle_band = data[column].rolling(window=period).mean()
        std = data[column].rolling(window=period).std()
        
        upper_band = middle_band + (std * std_dev)
        lower_band = middle_band - (std * std_dev)
        
        return upper_band, middle_band, lower_band
    
    @staticmethod
    def calculate_stochastic(data: pd.DataFrame, period: int = 14) -> Tuple[pd.Series, pd.Series]:
        """
        Calculate Stochastic Oscillator
        Returns: (%K, %D)
        """
        low_min = data['Low'].rolling(window=period).min()
        high_max = data['High'].rolling(window=period).max()
        
        k_percent = 100 * ((data['Close'] - low_min) / (high_max - low_min))
        d_percent = k_percent.rolling(window=3).mean()
        
        return k_percent, d_percent
    
    @staticmethod
    def calculate_atr(data: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Average True Range (ATR) - Volatility indicator"""
        high_low = data['High'] - data['Low']
        high_close = np.abs(data['High'] - data['Close'].shift())
        low_close = np.abs(data['Low'] - data['Close'].shift())
        
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = true_range.rolling(window=period).mean()
        
        return atr
    
    @staticmethod
    def calculate_obv(data: pd.DataFrame) -> pd.Series:
        """Calculate On-Balance Volume (OBV)"""
        obv = (np.sign(data['Close'].diff()) * data['Volume']).fillna(0).cumsum()
        return obv
    
    @staticmethod
    def calculate_adx(data: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Average Directional Index (ADX) - Trend strength"""
        high_diff = data['High'].diff()
        low_diff = -data['Low'].diff()
        
        plus_dm = high_diff.where((high_diff > low_diff) & (high_diff > 0), 0)
        minus_dm = low_diff.where((low_diff > high_diff) & (low_diff > 0), 0)
        
        atr = TechnicalIndicators.calculate_atr(data, period)
        
        plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)
        
        dx = 100 * np.abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(window=period).mean()
        
        return adx
    
    @staticmethod
    def add_all_indicators(data: pd.DataFrame) -> pd.DataFrame:
        """Add all technical indicators to the dataframe"""
        df = data.copy()
        
        # Moving Averages
        df['SMA_20'] = TechnicalIndicators.calculate_sma(df, 20)
        df['SMA_50'] = TechnicalIndicators.calculate_sma(df, 50)
        df['EMA_12'] = TechnicalIndicators.calculate_ema(df, 12)
        df['EMA_26'] = TechnicalIndicators.calculate_ema(df, 26)
        
        # RSI
        df['RSI'] = TechnicalIndicators.calculate_rsi(df)
        
        # MACD
        macd, signal, hist = TechnicalIndicators.calculate_macd(df)
        df['MACD'] = macd
        df['MACD_Signal'] = signal
        df['MACD_Hist'] = hist
        
        # Bollinger Bands
        upper, middle, lower = TechnicalIndicators.calculate_bollinger_bands(df)
        df['BB_Upper'] = upper
        df['BB_Middle'] = middle
        df['BB_Lower'] = lower
        
        # Stochastic
        k, d = TechnicalIndicators.calculate_stochastic(df)
        df['Stoch_K'] = k
        df['Stoch_D'] = d
        
        # ATR
        df['ATR'] = TechnicalIndicators.calculate_atr(df)
        
        # OBV
        df['OBV'] = TechnicalIndicators.calculate_obv(df)
        
        # ADX
        df['ADX'] = TechnicalIndicators.calculate_adx(df)
        
        return df
    
    @staticmethod
    def get_indicator_signals(data: pd.DataFrame) -> Dict:
        """
        Get trading signals based on technical indicators
        Returns a dictionary with signal interpretations
        """
        if data.empty or len(data) < 2:
            return {}
        
        latest = data.iloc[-1]
        prev = data.iloc[-2]
        
        signals = {
            'timestamp': str(data.index[-1]),
            'price': round(latest['Close'], 2),
            'indicators': {}
        }
        
        # RSI Signal
        if 'RSI' in latest:
            rsi = latest['RSI']
            if rsi > 70:
                signals['indicators']['RSI'] = {'value': round(rsi, 2), 'signal': 'Overbought', 'action': 'SELL'}
            elif rsi < 30:
                signals['indicators']['RSI'] = {'value': round(rsi, 2), 'signal': 'Oversold', 'action': 'BUY'}
            else:
                signals['indicators']['RSI'] = {'value': round(rsi, 2), 'signal': 'Neutral', 'action': 'HOLD'}
        
        # MACD Signal
        if 'MACD' in latest and 'MACD_Signal' in latest:
            macd_cross = (latest['MACD'] > latest['MACD_Signal']) and (prev['MACD'] <= prev['MACD_Signal'])
            macd_cross_down = (latest['MACD'] < latest['MACD_Signal']) and (prev['MACD'] >= prev['MACD_Signal'])
            
            if macd_cross:
                signals['indicators']['MACD'] = {'signal': 'Bullish Crossover', 'action': 'BUY'}
            elif macd_cross_down:
                signals['indicators']['MACD'] = {'signal': 'Bearish Crossover', 'action': 'SELL'}
            else:
                signals['indicators']['MACD'] = {'signal': 'No Crossover', 'action': 'HOLD'}
        
        # Bollinger Bands Signal
        if all(k in latest for k in ['BB_Upper', 'BB_Lower', 'Close']):
            if latest['Close'] > latest['BB_Upper']:
                signals['indicators']['Bollinger'] = {'signal': 'Above Upper Band', 'action': 'SELL'}
            elif latest['Close'] < latest['BB_Lower']:
                signals['indicators']['Bollinger'] = {'signal': 'Below Lower Band', 'action': 'BUY'}
            else:
                signals['indicators']['Bollinger'] = {'signal': 'Within Bands', 'action': 'HOLD'}
        
        # Moving Average Signal
        if 'SMA_20' in latest and 'SMA_50' in latest:
            if latest['SMA_20'] > latest['SMA_50'] and prev['SMA_20'] <= prev['SMA_50']:
                signals['indicators']['MA_Cross'] = {'signal': 'Golden Cross', 'action': 'BUY'}
            elif latest['SMA_20'] < latest['SMA_50'] and prev['SMA_20'] >= prev['SMA_50']:
                signals['indicators']['MA_Cross'] = {'signal': 'Death Cross', 'action': 'SELL'}
            elif latest['Close'] > latest['SMA_20']:
                signals['indicators']['MA_Cross'] = {'signal': 'Above SMA20', 'action': 'BULLISH'}
            else:
                signals['indicators']['MA_Cross'] = {'signal': 'Below SMA20', 'action': 'BEARISH'}
        
        # ADX Trend Strength
        if 'ADX' in latest:
            adx = latest['ADX']
            if adx > 25:
                signals['indicators']['ADX'] = {'value': round(adx, 2), 'signal': 'Strong Trend', 'action': 'TREND'}
            else:
                signals['indicators']['ADX'] = {'value': round(adx, 2), 'signal': 'Weak Trend', 'action': 'RANGE'}
        
        return signals


if __name__ == "__main__":
    # Test with sample data
    from nse_data_fetcher import NSEDataFetcher
    
    fetcher = NSEDataFetcher()
    df = fetcher.fetch_stock_data('RELIANCE.NS', period='3mo')
    
    if df is not None:
        print("Adding technical indicators...")
        df_with_indicators = TechnicalIndicators.add_all_indicators(df)
        print(df_with_indicators.tail())
        
        print("\nGetting signals...")
        signals = TechnicalIndicators.get_indicator_signals(df_with_indicators)
        import json
        print(json.dumps(signals, indent=2))
