"""
Модуль для завантаження історичних даних валютних пар
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import os


class ForexDataLoader:
    """Клас для завантаження даних валютних пар"""
    
    def __init__(self, cache_dir='data'):
        """
        Ініціалізація завантажувача даних
        
        Args:
            cache_dir: Директорія для кешування даних
        """
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
    
    def load_data(self, symbol='EURUSD=X', period='2y', interval='1h'):
        """
        Завантаження історичних даних валютної пари
        
        Args:
            symbol: Символ валютної пари (наприклад, 'EURUSD=X' для EUR/USD)
            period: Період даних ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max')
            interval: Інтервал ('1m', '5m', '15m', '30m', '1h', '1d', '1wk', '1mo')
        
        Returns:
            DataFrame з історичними даними (Open, High, Low, Close, Volume)
        """
        print(f"Завантаження даних для {symbol}...")
        
        # Завантаження даних через yfinance
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)
        
        if df.empty:
            raise ValueError(f"Не вдалося завантажити дані для {symbol}")
        
        # Очищення даних
        df = df.dropna()
        
        # Додавання додаткових стовпців
        df['Returns'] = df['Close'].pct_change()
        df['Price_Change'] = df['Close'].diff()
        
        print(f"Завантажено {len(df)} записів від {df.index[0]} до {df.index[-1]}")
        
        return df
    
    def load_multiple_pairs(self, symbols, period='2y', interval='1h'):
        """
        Завантаження даних для кількох валютних пар
        
        Args:
            symbols: Список символів валютних пар
            period: Період даних
            interval: Інтервал
        
        Returns:
            Словник з DataFrame для кожної пари
        """
        data = {}
        for symbol in symbols:
            try:
                data[symbol] = self.load_data(symbol, period, interval)
            except Exception as e:
                print(f"Помилка завантаження {symbol}: {e}")
        
        return data
    
    def get_latest_data(self, symbol='EURUSD=X', interval='1h', bars=100):
        """
        Отримання останніх даних для реального часу
        
        Args:
            symbol: Символ валютної пари
            interval: Інтервал
            bars: Кількість останніх барів
        
        Returns:
            DataFrame з останніми даними
        """
        ticker = yf.Ticker(symbol)
        df = ticker.history(period='1mo', interval=interval)
        
        if df.empty:
            raise ValueError(f"Не вдалося завантажити дані для {symbol}")
        
        # Повернення останніх N барів
        return df.tail(bars)


if __name__ == "__main__":
    # Тестування завантаження даних
    loader = ForexDataLoader()
    
    # Завантаження EUR/USD
    data = loader.load_data('EURUSD=X', period='1y', interval='1h')
    print("\nПерші 5 записів:")
    print(data.head())
    print("\nОстанні 5 записів:")
    print(data.tail())
    print(f"\nФорма даних: {data.shape}")
