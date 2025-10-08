"""
Модуль з додатковими технічними індикаторами
"""
import pandas as pd
import numpy as np


class AdvancedIndicators:
    """Клас з розширеними технічними індикаторами"""
    
    @staticmethod
    def calculate_ichimoku(high, low, close, tenkan_period=9, kijun_period=26, senkou_b_period=52):
        """
        Ichimoku Cloud (Хмара Ішимоку)
        
        Args:
            high: Series з максимальними цінами
            low: Series з мінімальними цінами
            close: Series з цінами закриття
            tenkan_period: Період Tenkan-sen
            kijun_period: Період Kijun-sen
            senkou_b_period: Період Senkou Span B
        
        Returns:
            DataFrame з компонентами Ichimoku
        """
        # Tenkan-sen (Conversion Line)
        tenkan_high = high.rolling(window=tenkan_period).max()
        tenkan_low = low.rolling(window=tenkan_period).min()
        tenkan_sen = (tenkan_high + tenkan_low) / 2
        
        # Kijun-sen (Base Line)
        kijun_high = high.rolling(window=kijun_period).max()
        kijun_low = low.rolling(window=kijun_period).min()
        kijun_sen = (kijun_high + kijun_low) / 2
        
        # Senkou Span A (Leading Span A)
        senkou_span_a = ((tenkan_sen + kijun_sen) / 2).shift(kijun_period)
        
        # Senkou Span B (Leading Span B)
        senkou_high = high.rolling(window=senkou_b_period).max()
        senkou_low = low.rolling(window=senkou_b_period).min()
        senkou_span_b = ((senkou_high + senkou_low) / 2).shift(kijun_period)
        
        # Chikou Span (Lagging Span)
        chikou_span = close.shift(-kijun_period)
        
        return pd.DataFrame({
            'tenkan_sen': tenkan_sen,
            'kijun_sen': kijun_sen,
            'senkou_span_a': senkou_span_a,
            'senkou_span_b': senkou_span_b,
            'chikou_span': chikou_span,
            'cloud_top': senkou_span_a.combine(senkou_span_b, max),
            'cloud_bottom': senkou_span_a.combine(senkou_span_b, min)
        })
    
    @staticmethod
    def calculate_fibonacci_levels(high, low, lookback=100):
        """
        Рівні Фібоначчі
        
        Args:
            high: Series з максимальними цінами
            low: Series з мінімальними цінами
            lookback: Період для визначення max/min
        
        Returns:
            DataFrame з рівнями Фібоначчі
        """
        max_price = high.rolling(window=lookback).max()
        min_price = low.rolling(window=lookback).min()
        diff = max_price - min_price
        
        # Рівні Фібоначчі
        fib_levels = {
            'fib_0': min_price,
            'fib_236': min_price + 0.236 * diff,
            'fib_382': min_price + 0.382 * diff,
            'fib_500': min_price + 0.500 * diff,
            'fib_618': min_price + 0.618 * diff,
            'fib_786': min_price + 0.786 * diff,
            'fib_100': max_price
        }
        
        return pd.DataFrame(fib_levels)
    
    @staticmethod
    def calculate_pivot_points(high, low, close):
        """
        Pivot Points (Точки розвороту)
        
        Args:
            high: Series з максимальними цінами
            low: Series з мінімальними цінами
            close: Series з цінами закриття
        
        Returns:
            DataFrame з pivot points
        """
        # Стандартні Pivot Points
        pivot = (high + low + close) / 3
        
        # Рівні підтримки та опору
        r1 = 2 * pivot - low
        s1 = 2 * pivot - high
        r2 = pivot + (high - low)
        s2 = pivot - (high - low)
        r3 = high + 2 * (pivot - low)
        s3 = low - 2 * (high - pivot)
        
        return pd.DataFrame({
            'pivot': pivot,
            'r1': r1,
            'r2': r2,
            'r3': r3,
            's1': s1,
            's2': s2,
            's3': s3
        })
    
    @staticmethod
    def calculate_donchian_channel(high, low, period=20):
        """
        Donchian Channel (Канал Дончіана)
        
        Args:
            high: Series з максимальними цінами
            low: Series з мінімальними цінами
            period: Період каналу
        
        Returns:
            DataFrame з каналом Дончіана
        """
        upper = high.rolling(window=period).max()
        lower = low.rolling(window=period).min()
        middle = (upper + lower) / 2
        
        return pd.DataFrame({
            'donchian_upper': upper,
            'donchian_middle': middle,
            'donchian_lower': lower,
            'donchian_width': upper - lower
        })
    
    @staticmethod
    def calculate_keltner_channel(high, low, close, period=20, atr_period=10, multiplier=2):
        """
        Keltner Channel (Канал Кельтнера)
        
        Args:
            high: Series з максимальними цінами
            low: Series з мінімальними цінами
            close: Series з цінами закриття
            period: Період EMA
            atr_period: Період ATR
            multiplier: Множник ATR
        
        Returns:
            DataFrame з каналом Кельтнера
        """
        # EMA
        ema = close.ewm(span=period, adjust=False).mean()
        
        # ATR
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=atr_period).mean()
        
        upper = ema + multiplier * atr
        lower = ema - multiplier * atr
        
        return pd.DataFrame({
            'keltner_upper': upper,
            'keltner_middle': ema,
            'keltner_lower': lower,
            'keltner_width': upper - lower
        })
    
    @staticmethod
    def calculate_supertrend(high, low, close, period=10, multiplier=3):
        """
        SuperTrend індикатор
        
        Args:
            high: Series з максимальними цінами
            low: Series з мінімальними цінами
            close: Series з цінами закриття
            period: Період ATR
            multiplier: Множник ATR
        
        Returns:
            DataFrame з SuperTrend
        """
        # ATR
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        
        # Basic Upper and Lower Bands
        hl_avg = (high + low) / 2
        basic_upper = hl_avg + multiplier * atr
        basic_lower = hl_avg - multiplier * atr
        
        # SuperTrend
        supertrend = pd.Series(index=close.index, dtype=float)
        direction = pd.Series(index=close.index, dtype=int)
        
        for i in range(period, len(close)):
            if i == period:
                supertrend.iloc[i] = basic_upper.iloc[i]
                direction.iloc[i] = -1
            else:
                if close.iloc[i] > supertrend.iloc[i-1]:
                    supertrend.iloc[i] = basic_lower.iloc[i]
                    direction.iloc[i] = 1
                else:
                    supertrend.iloc[i] = basic_upper.iloc[i]
                    direction.iloc[i] = -1
        
        return pd.DataFrame({
            'supertrend': supertrend,
            'supertrend_direction': direction
        })
    
    @staticmethod
    def calculate_parabolic_sar(high, low, close, af=0.02, max_af=0.2):
        """
        Parabolic SAR (Stop and Reverse)
        
        Args:
            high: Series з максимальними цінами
            low: Series з мінімальними цінами
            close: Series з цінами закриття
            af: Acceleration Factor
            max_af: Максимальний AF
        
        Returns:
            Series з Parabolic SAR
        """
        sar = close.copy()
        trend = pd.Series(1, index=close.index)  # 1 = uptrend, -1 = downtrend
        ep = high.copy()  # Extreme Point
        acceleration = af
        
        for i in range(1, len(close)):
            if trend.iloc[i-1] == 1:  # Uptrend
                sar.iloc[i] = sar.iloc[i-1] + acceleration * (ep.iloc[i-1] - sar.iloc[i-1])
                
                if low.iloc[i] < sar.iloc[i]:
                    trend.iloc[i] = -1
                    sar.iloc[i] = ep.iloc[i-1]
                    ep.iloc[i] = low.iloc[i]
                    acceleration = af
                else:
                    trend.iloc[i] = 1
                    if high.iloc[i] > ep.iloc[i-1]:
                        ep.iloc[i] = high.iloc[i]
                        acceleration = min(acceleration + af, max_af)
                    else:
                        ep.iloc[i] = ep.iloc[i-1]
            else:  # Downtrend
                sar.iloc[i] = sar.iloc[i-1] - acceleration * (sar.iloc[i-1] - ep.iloc[i-1])
                
                if high.iloc[i] > sar.iloc[i]:
                    trend.iloc[i] = 1
                    sar.iloc[i] = ep.iloc[i-1]
                    ep.iloc[i] = high.iloc[i]
                    acceleration = af
                else:
                    trend.iloc[i] = -1
                    if low.iloc[i] < ep.iloc[i-1]:
                        ep.iloc[i] = low.iloc[i]
                        acceleration = min(acceleration + af, max_af)
                    else:
                        ep.iloc[i] = ep.iloc[i-1]
        
        return pd.DataFrame({
            'psar': sar,
            'psar_trend': trend
        })


if __name__ == "__main__":
    # Приклад використання
    from data_loader import ForexDataLoader
    
    loader = ForexDataLoader()
    data = loader.load_data('EURUSD=X', period='6mo', interval='1d')
    
    ai = AdvancedIndicators()
    
    # Ichimoku
    ichimoku = ai.calculate_ichimoku(data['High'], data['Low'], data['Close'])
    print("Ichimoku Cloud:")
    print(ichimoku.tail())
    
    # Fibonacci
    fib = ai.calculate_fibonacci_levels(data['High'], data['Low'])
    print("\nFibonacci Levels:")
    print(fib.tail())
    
    # Pivot Points
    pivot = ai.calculate_pivot_points(data['High'], data['Low'], data['Close'])
    print("\nPivot Points:")
    print(pivot.tail())