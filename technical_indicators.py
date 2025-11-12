"""
Technical Indicators Module
Implements various technical analysis indicators
"""

import pandas as pd
import numpy as np
from ta.trend import SMAIndicator, EMAIndicator, MACD
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.volatility import BollingerBands, AverageTrueRange
from ta.volume import OnBalanceVolumeIndicator
from typing import Dict


class TechnicalIndicators:
    """Calculate technical indicators for trading analysis"""

    def __init__(self, data: pd.DataFrame):
        """
        Initialize with OHLCV data

        Args:
            data: DataFrame with Open, High, Low, Close, Volume columns
        """
        self.data = data.copy()

    def calculate_sma(self, period: int = 20) -> pd.Series:
        """Calculate Simple Moving Average"""
        return SMAIndicator(close=self.data['Close'], window=period).sma_indicator()

    def calculate_ema(self, period: int = 20) -> pd.Series:
        """Calculate Exponential Moving Average"""
        return EMAIndicator(close=self.data['Close'], window=period).ema_indicator()

    def calculate_rsi(self, period: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        return RSIIndicator(close=self.data['Close'], window=period).rsi()

    def calculate_macd(self) -> Dict[str, pd.Series]:
        """Calculate MACD indicator"""
        macd = MACD(close=self.data['Close'])
        return {
            'macd': macd.macd(),
            'signal': macd.macd_signal(),
            'histogram': macd.macd_diff()
        }

    def calculate_bollinger_bands(self, period: int = 20, std_dev: int = 2) -> Dict[str, pd.Series]:
        """Calculate Bollinger Bands"""
        bb = BollingerBands(close=self.data['Close'], window=period, window_dev=std_dev)
        return {
            'upper': bb.bollinger_hband(),
            'middle': bb.bollinger_mavg(),
            'lower': bb.bollinger_lband()
        }

    def calculate_stochastic(self, period: int = 14) -> Dict[str, pd.Series]:
        """Calculate Stochastic Oscillator"""
        stoch = StochasticOscillator(
            high=self.data['High'],
            low=self.data['Low'],
            close=self.data['Close'],
            window=period
        )
        return {
            'k': stoch.stoch(),
            'd': stoch.stoch_signal()
        }

    def calculate_atr(self, period: int = 14) -> pd.Series:
        """Calculate Average True Range (volatility indicator)"""
        return AverageTrueRange(
            high=self.data['High'],
            low=self.data['Low'],
            close=self.data['Close'],
            window=period
        ).average_true_range()

    def calculate_obv(self) -> pd.Series:
        """Calculate On-Balance Volume"""
        return OnBalanceVolumeIndicator(
            close=self.data['Close'],
            volume=self.data['Volume']
        ).on_balance_volume()

    def calculate_all_indicators(self) -> pd.DataFrame:
        """Calculate all indicators and return enriched DataFrame"""
        df = self.data.copy()

        # Moving Averages
        df['SMA_20'] = self.calculate_sma(20)
        df['SMA_50'] = self.calculate_sma(50)
        df['SMA_200'] = self.calculate_sma(200)
        df['EMA_12'] = self.calculate_ema(12)
        df['EMA_26'] = self.calculate_ema(26)

        # RSI
        df['RSI'] = self.calculate_rsi()

        # MACD
        macd = self.calculate_macd()
        df['MACD'] = macd['macd']
        df['MACD_Signal'] = macd['signal']
        df['MACD_Histogram'] = macd['histogram']

        # Bollinger Bands
        bb = self.calculate_bollinger_bands()
        df['BB_Upper'] = bb['upper']
        df['BB_Middle'] = bb['middle']
        df['BB_Lower'] = bb['lower']

        # Stochastic
        stoch = self.calculate_stochastic()
        df['Stoch_K'] = stoch['k']
        df['Stoch_D'] = stoch['d']

        # ATR
        df['ATR'] = self.calculate_atr()

        # OBV
        df['OBV'] = self.calculate_obv()

        return df

    def get_signal_summary(self) -> Dict:
        """Generate trading signals based on indicators"""
        df = self.calculate_all_indicators()

        if df.empty or len(df) < 2:
            return {'signal': 'HOLD', 'strength': 0, 'indicators': {}}

        latest = df.iloc[-1]
        prev = df.iloc[-2]

        signals = []
        indicators_status = {}

        # RSI Signal
        if pd.notna(latest['RSI']):
            if latest['RSI'] < 30:
                signals.append(('BUY', 'RSI Oversold'))
                indicators_status['RSI'] = f"Oversold ({latest['RSI']:.2f})"
            elif latest['RSI'] > 70:
                signals.append(('SELL', 'RSI Overbought'))
                indicators_status['RSI'] = f"Overbought ({latest['RSI']:.2f})"
            else:
                indicators_status['RSI'] = f"Neutral ({latest['RSI']:.2f})"

        # MACD Signal
        if pd.notna(latest['MACD']) and pd.notna(latest['MACD_Signal']):
            if latest['MACD'] > latest['MACD_Signal'] and prev['MACD'] <= prev['MACD_Signal']:
                signals.append(('BUY', 'MACD Bullish Crossover'))
                indicators_status['MACD'] = 'Bullish Crossover'
            elif latest['MACD'] < latest['MACD_Signal'] and prev['MACD'] >= prev['MACD_Signal']:
                signals.append(('SELL', 'MACD Bearish Crossover'))
                indicators_status['MACD'] = 'Bearish Crossover'
            else:
                indicators_status['MACD'] = 'No Crossover'

        # Moving Average Signal
        if pd.notna(latest['SMA_20']) and pd.notna(latest['SMA_50']):
            if latest['Close'] > latest['SMA_20'] > latest['SMA_50']:
                signals.append(('BUY', 'Price above MAs'))
                indicators_status['MA'] = 'Bullish'
            elif latest['Close'] < latest['SMA_20'] < latest['SMA_50']:
                signals.append(('SELL', 'Price below MAs'))
                indicators_status['MA'] = 'Bearish'
            else:
                indicators_status['MA'] = 'Mixed'

        # Bollinger Bands Signal
        if pd.notna(latest['BB_Lower']) and pd.notna(latest['BB_Upper']):
            if latest['Close'] < latest['BB_Lower']:
                signals.append(('BUY', 'Below Lower BB'))
                indicators_status['BB'] = 'Below Lower Band'
            elif latest['Close'] > latest['BB_Upper']:
                signals.append(('SELL', 'Above Upper BB'))
                indicators_status['BB'] = 'Above Upper Band'
            else:
                indicators_status['BB'] = 'Within Bands'

        # Stochastic Signal
        if pd.notna(latest['Stoch_K']) and pd.notna(latest['Stoch_D']):
            if latest['Stoch_K'] < 20 and latest['Stoch_D'] < 20:
                signals.append(('BUY', 'Stochastic Oversold'))
                indicators_status['Stochastic'] = 'Oversold'
            elif latest['Stoch_K'] > 80 and latest['Stoch_D'] > 80:
                signals.append(('SELL', 'Stochastic Overbought'))
                indicators_status['Stochastic'] = 'Overbought'
            else:
                indicators_status['Stochastic'] = 'Neutral'

        # Determine overall signal
        buy_signals = sum(1 for s in signals if s[0] == 'BUY')
        sell_signals = sum(1 for s in signals if s[0] == 'SELL')

        if buy_signals > sell_signals:
            overall_signal = 'BUY'
            strength = (buy_signals / len(signals)) * 100 if signals else 0
        elif sell_signals > buy_signals:
            overall_signal = 'SELL'
            strength = (sell_signals / len(signals)) * 100 if signals else 0
        else:
            overall_signal = 'HOLD'
            strength = 0

        return {
            'signal': overall_signal,
            'strength': strength,
            'indicators': indicators_status,
            'detailed_signals': signals,
            'price': latest['Close'],
            'volume': latest['Volume']
        }
