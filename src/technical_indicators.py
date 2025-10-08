"""
Модуль для розрахунку технічних індикаторів
"""
import pandas as pd
import numpy as np


class TechnicalIndicators:
    """Клас для розрахунку технічних індикаторів"""
    
    @staticmethod
    def calculate_sma(data, period=20):
        """
        Простa ковзна середня (Simple Moving Average)
        
        Args:
            data: Series з цінами
            period: Період для розрахунку
        
        Returns:
            Series з SMA
        """
        return data.rolling(window=period).mean()
    
    @staticmethod
    def calculate_ema(data, period=20):
        """
        Експоненційна ковзна середня (Exponential Moving Average)
        
        Args:
            data: Series з цінами
            period: Період для розрахунку
        
        Returns:
            Series з EMA
        """
        return data.ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def calculate_rsi(data, period=14):
        """
        Індекс відносної сили (Relative Strength Index)
        
        Args:
            data: Series з цінами
            period: Період для розрахунку
        
        Returns:
            Series з RSI (0-100)
        """
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    @staticmethod
    def calculate_macd(data, fast=12, slow=26, signal=9):
        """
        MACD (Moving Average Convergence Divergence)
        
        Args:
            data: Series з цінами
            fast: Період швидкої EMA
            slow: Період повільної EMA
            signal: Період сигнальної лінії
        
        Returns:
            Tuple (MACD, Signal Line, Histogram)
        """
        ema_fast = data.ewm(span=fast, adjust=False).mean()
        ema_slow = data.ewm(span=slow, adjust=False).mean()
        
        macd = ema_fast - ema_slow
        signal_line = macd.ewm(span=signal, adjust=False).mean()
        histogram = macd - signal_line
        
        return macd, signal_line, histogram
    
    @staticmethod
    def calculate_bollinger_bands(data, period=20, std_dev=2):
        """
        Смуги Боллінджера (Bollinger Bands)
        
        Args:
            data: Series з цінами
            period: Період для розрахунку
            std_dev: Кількість стандартних відхилень
        
        Returns:
            Tuple (Upper Band, Middle Band, Lower Band)
        """
        middle_band = data.rolling(window=period).mean()
        std = data.rolling(window=period).std()
        
        upper_band = middle_band + (std * std_dev)
        lower_band = middle_band - (std * std_dev)
        
        return upper_band, middle_band, lower_band
    
    @staticmethod
    def calculate_atr(high, low, close, period=14):
        """
        Середній справжній діапазон (Average True Range)
        
        Args:
            high: Series з максимальними цінами
            low: Series з мінімальними цінами
            close: Series з цінами закриття
            period: Період для розрахунку
        
        Returns:
            Series з ATR
        """
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        
        return atr
    
    @staticmethod
    def calculate_stochastic(high, low, close, period=14, smooth_k=3):
        """
        Стохастичний осцилятор (Stochastic Oscillator)
        
        Args:
            high: Series з максимальними цінами
            low: Series з мінімальними цінами
            close: Series з цінами закриття
            period: Період для розрахунку
            smooth_k: Період згладжування %K
        
        Returns:
            Tuple (%K, %D)
        """
        lowest_low = low.rolling(window=period).min()
        highest_high = high.rolling(window=period).max()
        
        k_percent = 100 * ((close - lowest_low) / (highest_high - lowest_low))
        k_percent = k_percent.rolling(window=smooth_k).mean()
        d_percent = k_percent.rolling(window=3).mean()
        
        return k_percent, d_percent
    
    @staticmethod
    def calculate_obv(close, volume):
        """
        On-Balance Volume (OBV)
        
        Args:
            close: Series з цінами закриття
            volume: Series з обсягами
        
        Returns:
            Series з OBV
        """
        obv = (np.sign(close.diff()) * volume).fillna(0).cumsum()
        return obv
    
    @staticmethod
    def calculate_adx(high, low, close, period=14):
        """
        Average Directional Index (ADX)
        
        Args:
            high: Series з максимальними цінами
            low: Series з мінімальними цінами
            close: Series з цінами закриття
            period: Період для розрахунку
        
        Returns:
            Series з ADX
        """
        # +DM та -DM
        high_diff = high.diff()
        low_diff = -low.diff()
        
        plus_dm = high_diff.where((high_diff > low_diff) & (high_diff > 0), 0)
        minus_dm = low_diff.where((low_diff > high_diff) & (low_diff > 0), 0)
        
        # ATR
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        
        # +DI та -DI
        plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)
        
        # DX та ADX
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(window=period).mean()
        
        return adx
    
    @staticmethod
    def calculate_cci(high, low, close, period=20):
        """
        Commodity Channel Index (CCI)
        
        Args:
            high: Series з максимальними цінами
            low: Series з мінімальними цінами
            close: Series з цінами закриття
            period: Період для розрахунку
        
        Returns:
            Series з CCI
        """
        typical_price = (high + low + close) / 3
        sma = typical_price.rolling(window=period).mean()
        mean_deviation = typical_price.rolling(window=period).apply(
            lambda x: np.abs(x - x.mean()).mean()
        )
        
        cci = (typical_price - sma) / (0.015 * mean_deviation)
        
        return cci


if __name__ == "__main__":
    # Тестування індикаторів
    from data_loader import ForexDataLoader
    
    loader = ForexDataLoader()
    data = loader.load_data('EURUSD=X', period='6mo', interval='1h')
    
    ti = TechnicalIndicators()
    
    # Розрахунок індикаторів
    data['SMA_20'] = ti.calculate_sma(data['Close'], 20)
    data['EMA_20'] = ti.calculate_ema(data['Close'], 20)
    data['RSI'] = ti.calculate_rsi(data['Close'])
    
    macd, signal, hist = ti.calculate_macd(data['Close'])
    data['MACD'] = macd
    data['MACD_Signal'] = signal
    data['MACD_Hist'] = hist
    
    upper, middle, lower = ti.calculate_bollinger_bands(data['Close'])
    data['BB_Upper'] = upper
    data['BB_Middle'] = middle
    data['BB_Lower'] = lower
    
    data['ATR'] = ti.calculate_atr(data['High'], data['Low'], data['Close'])
    
    print("Дані з технічними індикаторами:")
    print(data[['Close', 'SMA_20', 'RSI', 'MACD', 'BB_Upper', 'BB_Lower', 'ATR']].tail(10))
