"""
НАЙПОТУЖНІША СИСТЕМА ПРОГНОЗУВАННЯ НА КОНКРЕТНИЙ ЧАС
Використовує ВСЕ: технічні індикатори, розширені індикатори, новини, економічні дані, ансамбль моделей
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.data_loader import ForexDataLoader
from src.feature_engineering import FeatureEngineer
from src.time_predictor import TimePricePredictor
from src.advanced_indicators import AdvancedIndicators
from src.news_sentiment import NewsSentimentAnalyzer
from src.fundamental_data import FundamentalDataLoader
import pandas as pd
from datetime import datetime

# API ключі
NEWS_API_KEY = 'bd1cccf524cc416a8cce3ace69705d66'
FRED_API_KEY = 'ad1b239587020b611037dbe2c1cc6c56'


class UltimateTimePredictionSystem:
    """Найпотужніша система прогнозування на конкретний час"""
    
    def __init__(self, symbol='EURUSD=X'):
        self.symbol = symbol
        self.loader = ForexDataLoader()
        self.engineer = FeatureEngineer()
        self.advanced_indicators = AdvancedIndicators()
        self.news_analyzer = NewsSentimentAnalyzer(NEWS_API_KEY)
        self.fundamental_loader = FundamentalDataLoader(FRED_API_KEY)
        self.time_predictor = None
        
    def load_and_prepare_all_data(self, period='5d', interval='1m', prediction_minutes=15):
        """Завантаження ВСІХ даних з усіма можливими ознаками"""
        
        print(f"\n📥 Завантаження даних {self.symbol} ({interval} таймфрейм)...")
        
        # 1. Базові дані
        data = self.loader.load_data(self.symbol, period=period, interval=interval)
        print(f"✓ Завантажено {len(data)} барів")
        
        # 2. Базові технічні індикатори
        print("\n🔧 Створення базових індикаторів...")
        features = self.engineer.create_features(data)
        print(f"✓ Базових ознак: {len(features.columns)}")
        
        # 3. Розширені індикатори
        print("\n📈 Додавання розширених індикаторів...")
        
        try:
            # Ichimoku
            ichimoku = self.advanced_indicators.calculate_ichimoku(
                data['High'], data['Low'], data['Close']
            )
            for col in ichimoku.columns:
                features[f'adv_{col}'] = ichimoku[col]
            print("  ✓ Ichimoku Cloud")
            
            # Fibonacci
            fib = self.advanced_indicators.calculate_fibonacci_levels(
                data['High'], data['Low'], lookback=50
            )
            for col in fib.columns:
                features[f'adv_{col}'] = fib[col]
            print("  ✓ Fibonacci рівні")
            
            # Pivot Points
            pivot = self.advanced_indicators.calculate_pivot_points(
                data['High'], data['Low'], data['Close']
            )
            for col in pivot.columns:
                features[f'adv_{col}'] = pivot[col]
            print("  ✓ Pivot Points")
            
            # Parabolic SAR
            psar = self.advanced_indicators.calculate_parabolic_sar(
                data['High'], data['Low'], data['Close']
            )
            for col in psar.columns:
                features[f'adv_{col}'] = psar[col]
            print("  ✓ Parabolic SAR")
            
        except Exception as e:
            print(f"  ⚠️  Помилка розширених індикаторів: {e}")
        
        # 4. Аналіз новин
        print("\n📰 Аналіз новин...")
        try:
            # Конвертуємо символ в формат для новин (EURUSD=X -> EUR/USD)
            currency_pair = self.symbol.replace('=X', '').replace('USD', '/USD').replace('EUR', 'EUR/')
            if '/' not in currency_pair:
                currency_pair = currency_pair[:3] + '/' + currency_pair[3:]
            
            sentiment = self.news_analyzer.get_sentiment_features(currency_pair)
            for key, value in sentiment.items():
                features[key] = value
            print(f"  ✓ Додано сентимент новин для {currency_pair} (оцінка: {sentiment.get('news_sentiment_score', 0):.3f})")
        except Exception as e:
            print(f"  ⚠️  Новини недоступні: {e}")
        
        # 5. Фундаментальні дані (опціонально, для денних даних)
        if interval in ['1d', '1h']:
            print("\n🏛️ Завантаження економічних даних...")
            try:
                fundamental_data = self.fundamental_loader.get_all_fundamental_data()
                if not fundamental_data.empty:
                    # Ресемплінг до потрібного інтервалу
                    fundamental_resampled = fundamental_data.resample(
                        '1D' if interval == '1d' else '1H'
                    ).ffill()
                    features = features.join(fundamental_resampled, how='left')
                    print(f"  ✓ Додано {len(fundamental_data.columns)} економічних показників")
            except Exception as e:
                print(f"  ⚠️  Економічні дані недоступні: {e}")
        
        # Очищення NaN
        features = features.fillna(method='ffill').fillna(method='bfill')
        features = features.dropna(how='all')
        
        print(f"\n✅ ВСЬОГО ОЗНАК: {len(features.columns)}")
        print(f"✅ ВСЬОГО ЗАПИСІВ: {len(features)}")
        
        return features, data
    
    def train_predictor(self, features, prediction_minutes=15, interval='1m'):
        """Навчання моделі прогнозування"""
        
        # Розрахунок кількості періодів
        interval_minutes = {
            '1m': 1, '5m': 5, '15m': 15, '30m': 30, '1h': 60
        }
        minutes_per_period = interval_minutes.get(interval, 1)
        prediction_periods = prediction_minutes // minutes_per_period
        
        print(f"\n🧠 Навчання моделі прогнозування...")
        print(f"   Прогноз на {prediction_minutes} хвилин = {prediction_periods} періодів")
        
        self.time_predictor = TimePricePredictor(prediction_periods=prediction_periods)
        metrics = self.time_predictor.train(features, test_size=0.2)
        
        return metrics
    
    def get_prediction(self, features, current_price):
        """Отримання прогнозу"""
        
        if self.time_predictor is None:
            raise ValueError("Модель не навчена!")
        
        prediction = self.time_predictor.predict_future_price(features)
        
        return prediction


def main():
    print("="*70)
    print("🚀 НАЛАШТУВАННЯ ПРОГНОЗУ")
    print("="*70)
    
    # Введення валютної пари
    print("\nВведіть валютну пару (наприклад: EURUSD=X, GBPUSD=X, USDJPY=X, BTCUSD=X):")
    SYMBOL = input("Пара: ").strip().upper() or 'EURUSD=X'
    
    # Введення таймфрейму
    print("\nВведіть таймфрейм (1m, 5m, 15m, 30m, 1h):")
    print("  1m  - 1 хвилина (найточніший, дані за 7 днів)")
    print("  5m  - 5 хвилин (дані за 60 днів)")
    print("  15m - 15 хвилин (дані за 60 днів)")
    INTERVAL = input("Таймфрейм: ").strip().lower() or '5m'
    
    # Введення часу прогнозу
    print("\nНа скільки хвилин прогнозувати? (5-240):")
    PREDICTION_MINUTES = int(input("Хвилини: ").strip() or 15)
    
    PERIOD = '5d'  # Додайте цей рядок
    
    # Виведення налаштувань
    print("\n" + "="*70)
    print(" "*10 + "🚀 НАЙПОТУЖНІША СИСТЕМА ПРОГНОЗУВАННЯ")
    print("="*70)
    print(f"\n📊 Налаштування:")
    print(f"   • Валютна пара: {SYMBOL}")
    print(f"   • Таймфрейм: {INTERVAL}")
    print(f"   • Прогноз на: {PREDICTION_MINUTES} хвилин вперед")
    print(f"   • Період даних: {PERIOD}")
    
    # Ініціалізація системи
    system = UltimateTimePredictionSystem(SYMBOL)
    
    # Завантаження та підготовка даних
    features, raw_data = system.load_and_prepare_all_data(
        period=PERIOD,
        interval=INTERVAL,
        prediction_minutes=PREDICTION_MINUTES
    )
    
    # Навчання моделі
    metrics = system.train_predictor(features, PREDICTION_MINUTES, INTERVAL)
    
    # Отримання прогнозу
    current_price = raw_data['Close'].iloc[-1]
    prediction = system.get_prediction(features, current_price)
    
    # Виведення результатів
    print("\n" + "="*70)
    print(" "*15 + "🎯 ПРОГНОЗ НА КОНКРЕТНИЙ ЧАС")
    print("="*70)
    
    current_time_str = prediction['current_time'].strftime('%Y-%m-%d %H:%M:%S')
    prediction_time_str = prediction['prediction_time'].strftime('%Y-%m-%d %H:%M:%S')
    
    print(f"\n⏰ ЗАРАЗ:")
    print(f"   Час: {current_time_str}")
    print(f"   Ціна: {prediction['current_price']:.5f}")
    
    print(f"\n🔮 ПРОГНОЗ НА: {prediction_time_str}")
    print(f"   Через: {PREDICTION_MINUTES} хвилин")
    print(f"   Прогнозована ціна: {prediction['predicted_price']:.5f}")
    
    print(f"\n📈 ОЧІКУВАНА ЗМІНА:")
    print(f"   Абсолютна: {prediction['price_change']:+.5f}")
    print(f"   Відсоткова: {prediction['price_change_pct']:+.3f}%")
    
    print(f"\n🎯 НАПРЯМОК: {prediction['direction']}")
    print(f"💡 СИГНАЛ: {prediction['signal']}")
    
    print(f"\n📊 ЯКІСТЬ МОДЕЛІ:")
    print(f"   Точність напрямку: {metrics['test_direction_accuracy']:.1%}")
    print(f"   Середня помилка: {metrics['test_mae']:.5f}")
    print(f"   R² Score: {metrics['test_r2']:.3f}")
    
    print("\n" + "="*70)
    
    # Інтерпретація
    print("\n💡 РЕКОМЕНДАЦІЯ:")
    if prediction['signal'] == 'BUY':
        print(f"   ✅ Рекомендується КУПУВАТИ")
        print(f"   Очікується зростання до {prediction['predicted_price']:.5f}")
        print(f"   Потенційний прибуток: {prediction['price_change_pct']:.2f}%")
    elif prediction['signal'] == 'SELL':
        print(f"   ⚠️  Рекомендується ПРОДАВАТИ")
        print(f"   Очікується падіння до {prediction['predicted_price']:.5f}")
        print(f"   Потенційний прибуток від шорту: {abs(prediction['price_change_pct']):.2f}%")
    else:
        print(f"   ➡️  Рекомендується УТРИМУВАТИ")
        print(f"   Очікується бічний рух (зміна < 0.1%)")
    
    print("\n⚠️  ЗАСТЕРЕЖЕННЯ:")
    print("   Це прогноз на основі ML моделі та історичних даних.")
    print("   Використовуйте лише для навчальних цілей!")
    
    print("\n" + "="*70)
    
    # Збереження моделі
    system.time_predictor.save_model(f'models/ultimate_predictor_{INTERVAL}.pkl')
    print(f"\n✓ Модель збережена: models/ultimate_predictor_{INTERVAL}.pkl")
    
    input("\nНатисніть Enter...")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Помилка: {e}")
        import traceback
        traceback.print_exc()
        input("\nНатисніть Enter...")
