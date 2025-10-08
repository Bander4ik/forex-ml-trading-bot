"""
Модуль для створення ознак (features) для машинного навчання
"""
import pandas as pd
import numpy as np
from .technical_indicators import TechnicalIndicators


class FeatureEngineer:
    """Клас для створення ознак з історичних даних"""
    
    def __init__(self):
        self.ti = TechnicalIndicators()
    
    def create_features(self, df, include_advanced=True):
        """
        Створення всіх ознак для навчання моделі
        
        Args:
            df: DataFrame з історичними даними (OHLCV)
            include_advanced: Чи включати розширені індикатори
        
        Returns:
            DataFrame з усіма ознаками та цільовою змінною
        """
        data = df.copy()
        
        print("Створення технічних індикаторів...")
        
        # Ковзні середні (зменшені періоди для денних даних)
        for period in [5, 10, 20, 50]:
            data[f'SMA_{period}'] = self.ti.calculate_sma(data['Close'], period)
            data[f'EMA_{period}'] = self.ti.calculate_ema(data['Close'], period)
        
        # RSI для різних періодів
        for period in [7, 14, 21]:
            data[f'RSI_{period}'] = self.ti.calculate_rsi(data['Close'], period)
        
        # MACD
        macd, signal, hist = self.ti.calculate_macd(data['Close'])
        data['MACD'] = macd
        data['MACD_Signal'] = signal
        data['MACD_Hist'] = hist
        
        # Bollinger Bands
        for period in [20, 50]:
            upper, middle, lower = self.ti.calculate_bollinger_bands(data['Close'], period)
            data[f'BB_Upper_{period}'] = upper
            data[f'BB_Middle_{period}'] = middle
            data[f'BB_Lower_{period}'] = lower
            data[f'BB_Width_{period}'] = (upper - lower) / middle
            data[f'BB_Position_{period}'] = (data['Close'] - lower) / (upper - lower)
        
        # ATR
        data['ATR_14'] = self.ti.calculate_atr(data['High'], data['Low'], data['Close'], 14)
        data['ATR_20'] = self.ti.calculate_atr(data['High'], data['Low'], data['Close'], 20)
        
        # Stochastic
        k, d = self.ti.calculate_stochastic(data['High'], data['Low'], data['Close'])
        data['Stoch_K'] = k
        data['Stoch_D'] = d
        
        # OBV
        data['OBV'] = self.ti.calculate_obv(data['Close'], data['Volume'])
        
        # ADX
        data['ADX'] = self.ti.calculate_adx(data['High'], data['Low'], data['Close'])
        
        # CCI
        data['CCI'] = self.ti.calculate_cci(data['High'], data['Low'], data['Close'])
        
        print("Створення додаткових ознак...")
        
        # Ціна відносно ковзних середніх
        for period in [20, 50]:
            data[f'Price_to_SMA_{period}'] = data['Close'] / data[f'SMA_{period}']
        
        # Momentum індикатори
        for period in [1, 5, 10, 20]:
            data[f'ROC_{period}'] = data['Close'].pct_change(period) * 100
            data[f'Momentum_{period}'] = data['Close'] - data['Close'].shift(period)
        
        # Волатильність
        for period in [5, 10, 20]:
            data[f'Volatility_{period}'] = data['Close'].pct_change().rolling(period).std()
        
        # High-Low spread
        data['HL_Spread'] = (data['High'] - data['Low']) / data['Close']
        
        # Відстань до максимуму/мінімуму
        for period in [20, 50]:
            data[f'Distance_to_High_{period}'] = (data['High'].rolling(period).max() - data['Close']) / data['Close']
            data[f'Distance_to_Low_{period}'] = (data['Close'] - data['Low'].rolling(period).min()) / data['Close']
        
        # Обсяг
        data['Volume_SMA_20'] = data['Volume'].rolling(20).mean()
        data['Volume_Ratio'] = data['Volume'] / data['Volume_SMA_20']
        
        # Часові ознаки
        data['Hour'] = data.index.hour
        data['DayOfWeek'] = data.index.dayofweek
        data['Month'] = data.index.month
        
        # Тренд (кут нахилу)
        for period in [10, 20]:
            data[f'Trend_{period}'] = self._calculate_trend(data['Close'], period)
        
        print("Створення цільової змінної...")
        
        # Цільова змінна: майбутня прибутковість
        # Прогнозуємо, чи буде ціна вище через N періодів
        future_periods = 3  # Прогноз на 3 періоди вперед (зменшено для стабільності)
        data['Future_Return'] = data['Close'].shift(-future_periods) / data['Close'] - 1
        
        # Створення міток класів: BUY (1), SELL (-1), HOLD (0)
        # Адаптивний поріг залежно від волатильності
        volatility = data['Close'].pct_change().std()
        threshold = max(0.0003, volatility * 0.5)  # Мінімум 0.03%, або 50% від волатильності
        
        data['Target'] = 0  # HOLD за замовчуванням
        data.loc[data['Future_Return'] > threshold, 'Target'] = 1  # BUY
        data.loc[data['Future_Return'] < -threshold, 'Target'] = -1  # SELL
        
        print(f"Адаптивний поріг: {threshold*100:.3f}% (волатильність: {volatility*100:.3f}%)")
        
        # Діагностика NaN перед видаленням
        print(f"\nДіагностика NaN:")
        nan_counts = data.isna().sum()
        total_nans = nan_counts.sum()
        print(f"Загальна кількість NaN: {total_nans}")
        
        problematic_cols = nan_counts[nan_counts > 0].sort_values(ascending=False)
        if len(problematic_cols) > 0:
            print(f"Стовпці з NaN:")
            for col, count in problematic_cols.head(15).items():
                print(f"  {col}: {count}/{len(data)} ({count/len(data)*100:.1f}%)")
        
        # Спочатку заповнюємо NaN методом forward fill, потім backward fill
        data_before = len(data)
        print(f"\nЗаповнення NaN значень...")
        data = data.fillna(method='ffill').fillna(method='bfill')
        
        # Видаляємо тільки рядки, де ВСІ значення NaN (якщо такі є)
        data = data.dropna(how='all')
        data_after = len(data)
        
        print(f"\nСтворено {len(data.columns)} ознак")
        print(f"Записів до очищення: {data_before}")
        print(f"Записів після очищення: {data_after}")
        
        if len(data) == 0:
            print("\n❌ ПОМИЛКА: Всі дані видалені через NaN!")
            print("Спробуйте:")
            print("  1. Збільшити період даних")
            print("  2. Використати інший інтервал")
            print("  3. Зменшити кількість індикаторів")
            raise ValueError("Після обробки не залишилося даних.")
        
        print(f"Розподіл класів:\n{data['Target'].value_counts()}")
        
        return data
    
    def _calculate_trend(self, series, period):
        """
        Розрахунок тренду (кут нахилу лінійної регресії)
        
        Args:
            series: Series з цінами
            period: Період для розрахунку
        
        Returns:
            Series з кутами тренду
        """
        def linear_trend(x):
            if len(x) < 2:
                return 0
            y = np.array(x)
            X = np.arange(len(y))
            if np.std(X) == 0:
                return 0
            slope = np.polyfit(X, y, 1)[0]
            return slope / y[-1] if y[-1] != 0 else 0
        
        return series.rolling(window=period).apply(linear_trend, raw=False)
    
    def get_feature_names(self, df):
        """
        Отримання списку назв ознак (без цільової змінної)
        
        Args:
            df: DataFrame з ознаками
        
        Returns:
            List з назвами ознак
        """
        exclude_cols = ['Target', 'Future_Return', 'Open', 'High', 'Low', 'Close', 'Volume', 'Returns', 'Price_Change']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        return feature_cols


if __name__ == "__main__":
    from data_loader import ForexDataLoader
    
    # Завантаження даних
    loader = ForexDataLoader()
    data = loader.load_data('EURUSD=X', period='1y', interval='1h')
    
    # Створення ознак
    engineer = FeatureEngineer()
    features_df = engineer.create_features(data)
    
    print("\nПерші 5 рядків з ознаками:")
    print(features_df.head())
    
    print("\nОзнаки для навчання:")
    feature_names = engineer.get_feature_names(features_df)
    print(f"Кількість ознак: {len(feature_names)}")
    print(feature_names[:20])
