"""
ІНТЕЛЕКТУАЛЬНА СИСТЕМА З ПАМ'ЯТТЮ ТА БЕЗПЕРЕРВНИМ НАВЧАННЯМ
Модель запам'ятовує кожну ситуацію та стає розумнішою з кожним прогнозом
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.data_loader import ForexDataLoader
from src.feature_engineering import FeatureEngineer
from src.advanced_indicators import AdvancedIndicators
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import pickle
import json
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import time

# API ключі
NEWS_API_KEY = 'bd1cccf524cc416a8cce3ace69705d66'
FRED_API_KEY = 'ad1b239587020b611037dbe2c1cc6c56'


class IntelligentMemorySystem:
    """Система з пам'яттю та інтелектуальним навчанням"""
    
    def __init__(self, symbol='EURUSD=X', interval='5m', prediction_minutes=15):
        self.symbol = symbol
        self.interval = interval
        self.prediction_minutes = prediction_minutes
        
        # Компоненти
        self.loader = ForexDataLoader()
        self.engineer = FeatureEngineer()
        self.advanced_indicators = AdvancedIndicators()
        
        # Додаткові джерела даних
        from src.news_sentiment import NewsSentimentAnalyzer
        from src.fundamental_data import FundamentalDataLoader
        self.news_analyzer = NewsSentimentAnalyzer(NEWS_API_KEY)
        self.fundamental_loader = FundamentalDataLoader(FRED_API_KEY)
        
        # Модель та скейлер
        self.model = RandomForestRegressor(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            warm_start=True  # Дозволяє дообучення!
        )
        self.scaler = StandardScaler()
        self.feature_names = None
        
        # ПАМ'ЯТЬ СИСТЕМИ
        self.experience_database = []  # Всі ситуації
        self.prediction_history = []   # Історія прогнозів
        self.error_patterns = []       # Патерни помилок
        
        # Статистика
        self.total_predictions = 0
        self.correct_predictions = 0
        self.total_learning_iterations = 0
        self.is_trained = False
        
        # Завантаження збереженого досвіду
        self.load_experience()
    
    def load_experience(self):
        """Завантаження збереженого досвіду"""
        try:
            # Завантаження моделі
            if os.path.exists(f'memory/model_{self.symbol}_{self.interval}.pkl'):
                with open(f'memory/model_{self.symbol}_{self.interval}.pkl', 'rb') as f:
                    saved_data = pickle.load(f)
                    self.model = saved_data['model']
                    self.scaler = saved_data['scaler']
                    self.feature_names = saved_data['feature_names']
                    self.is_trained = True
                print("✓ Завантажено збережену модель з пам'яттю")
            
            # Завантаження досвіду
            if os.path.exists(f'memory/experience_{self.symbol}_{self.interval}.json'):
                with open(f'memory/experience_{self.symbol}_{self.interval}.json', 'r') as f:
                    data = json.load(f)
                    self.total_predictions = data.get('total_predictions', 0)
                    self.correct_predictions = data.get('correct_predictions', 0)
                    self.total_learning_iterations = data.get('iterations', 0)
                    # Завантажуємо останні 1000 записів досвіду
                    self.experience_database = data.get('experience', [])[-1000:]
                print(f"✓ Завантажено досвід: {len(self.experience_database)} ситуацій")
                print(f"  Всього прогнозів: {self.total_predictions}")
                print(f"  Ітерацій навчання: {self.total_learning_iterations}")
                
        except Exception as e:
            print(f"⚠️  Не вдалося завантажити досвід: {e}")
    
    def save_experience(self):
        """Збереження досвіду"""
        os.makedirs('memory', exist_ok=True)
        
        # Збереження моделі
        with open(f'memory/model_{self.symbol}_{self.interval}.pkl', 'wb') as f:
            pickle.dump({
                'model': self.model,
                'scaler': self.scaler,
                'feature_names': self.feature_names
            }, f)
        
        # Збереження досвіду
        with open(f'memory/experience_{self.symbol}_{self.interval}.json', 'w') as f:
            json.dump({
                'symbol': self.symbol,
                'interval': self.interval,
                'total_predictions': self.total_predictions,
                'correct_predictions': self.correct_predictions,
                'iterations': self.total_learning_iterations,
                'experience': self.experience_database[-1000:],  # Останні 1000
                'last_update': datetime.now().isoformat()
            }, f, indent=2)
        
        print("💾 Досвід збережено!")
    
    def prepare_features(self, data):
        """Підготовка всіх ознак"""
        features = self.engineer.create_features(data)
        
        # Додавання розширених індикаторів
        try:
            ichimoku = self.advanced_indicators.calculate_ichimoku(
                data['High'], data['Low'], data['Close']
            )
            for col in ichimoku.columns:
                features[f'adv_{col}'] = ichimoku[col]
            
            fib = self.advanced_indicators.calculate_fibonacci_levels(
                data['High'], data['Low'], lookback=50
            )
            for col in fib.columns:
                features[f'adv_{col}'] = fib[col]
            
            pivot = self.advanced_indicators.calculate_pivot_points(
                data['High'], data['Low'], data['Close']
            )
            for col in pivot.columns:
                features[f'adv_{col}'] = pivot[col]
        except:
            pass
        
        # 4. Аналіз новин
        try:
            currency_pair = self.symbol.replace('=X', '').replace('USD', '/USD').replace('EUR', 'EUR/')
            if '/' not in currency_pair:
                currency_pair = currency_pair[:3] + '/' + currency_pair[3:]
            
            sentiment = self.news_analyzer.get_sentiment_features(currency_pair)
            for key, value in sentiment.items():
                features[key] = value
            print(f"  ✓ Додано новини для {currency_pair}")
        except Exception as e:
            print(f"  ⚠️  Новини недоступні: {e}")
        
        # 5. Економічні дані (для годинних/денних даних)
        if self.interval in ['1h', '1d']:
            try:
                fundamental_data = self.fundamental_loader.get_all_fundamental_data()
                if not fundamental_data.empty:
                    features = features.join(fundamental_data, how='left')
                    print(f"  ✓ Додано економічні дані")
            except Exception as e:
                print(f"  ⚠️  Економічні дані недоступні: {e}")
        
        features = features.fillna(method='ffill').fillna(method='bfill')
        
        return features
    
    def initial_training(self):
        """Початкове навчання на історичних даних"""
        print("\n🧠 Початкове навчання на історичних даних...")
        
        # Вибір періоду залежно від інтервалу
        period_map = {'1m': '5d', '5m': '1mo', '15m': '1mo', '30m': '1mo', '1h': '3mo', '1d': '5y'}
        period = period_map.get(self.interval, '1mo')
        
        data = self.loader.load_data(self.symbol, period=period, interval=self.interval)
        features = self.prepare_features(data)
        
        # Підготовка даних для навчання
        interval_minutes = {'1m': 1, '5m': 5, '15m': 15, '30m': 30, '1h': 60}
        minutes_per_period = interval_minutes.get(self.interval, 5)
        prediction_periods = self.prediction_minutes // minutes_per_period
        
        # Виключення службових стовпців
        exclude_cols = ['Target', 'Future_Return', 'Future_Price', 'Open', 'High', 'Low', 'Close', 
                       'Volume', 'Returns', 'Price_Change', 'Future_Change_Pct']
        feature_cols = [col for col in features.columns if col not in exclude_cols]
        self.feature_names = feature_cols
        
        # Створення цільової змінної з правильним індексом
        X_all = features[feature_cols].values
        y_all = data['Close'].shift(-prediction_periods).values
        
        # Видалення NaN (останні prediction_periods рядків)
        valid_indices = ~np.isnan(y_all)
        X = X_all[valid_indices]
        y = y_all[valid_indices]
        
        if len(X) == 0:
            raise ValueError("Немає валідних даних після очищення!")
        
        print(f"  Валідних прикладів: {len(X)} з {len(X_all)}")
        
        # Нормалізація
        X_scaled = self.scaler.fit_transform(X)
        
        # Навчання
        print(f"  Навчання на {len(X)} прикладах...")
        self.model.fit(X_scaled, y)
        
        self.is_trained = True
        self.total_learning_iterations += 1
        
        print(f"✓ Початкове навчання завершено!")
        self.save_experience()
    
    def learn_from_experience(self, features, actual_price):
        """Навчання на конкретному досвіді (Online Learning)"""
        if not self.is_trained:
            return
        
        try:
            # Підготовка даних
            X = features[self.feature_names].values[-1:] 
            X_scaled = self.scaler.transform(X)
            y = np.array([actual_price])
            
            # Дообучення моделі (warm_start=True дозволяє це)
            self.model.n_estimators += 1  # Додаємо ще одне дерево
            self.model.fit(X_scaled, y)
            
            self.total_learning_iterations += 1
            
            print(f"  🧠 Модель навчилась на новому досвіді! (Ітерація #{self.total_learning_iterations})")
            
        except Exception as e:
            print(f"  ⚠️  Помилка навчання: {e}")
    
    def make_prediction(self):
        """Створення прогнозу з використанням ВСЬОГО досвіду"""
        
        # Якщо модель не навчена - навчаємо
        if not self.is_trained:
            self.initial_training()
        
        # Завантаження свіжих даних
        data = self.loader.load_data(self.symbol, period='5d', interval=self.interval)
        features = self.prepare_features(data)
        
        current_price = data['Close'].iloc[-1]
        current_time = data.index[-1]
        
        # Прогноз
        X = features[self.feature_names].values[-1:]
        X_scaled = self.scaler.transform(X)
        
        predicted_price = self.model.predict(X_scaled)[0]
        
        # Розрахунок часу прогнозу
        interval_minutes = {'1m': 1, '5m': 5, '15m': 15, '30m': 30, '1h': 60}
        minutes_per_period = interval_minutes.get(self.interval, 5)
        prediction_time = current_time + timedelta(minutes=self.prediction_minutes)
        
        # Визначення сигналу
        price_change = predicted_price - current_price
        price_change_pct = (price_change / current_price) * 100
        
        if price_change_pct > 0.05:
            signal = 'BUY'
            direction = 'ВГОРУ ⬆️'
        elif price_change_pct < -0.05:
            signal = 'SELL'
            direction = 'ВНИЗ ⬇️'
        else:
            signal = 'HOLD'
            direction = 'БОКОВИК ➡️'
        
        # Збереження прогнозу в історію
        prediction_record = {
            'timestamp': current_time.isoformat() if hasattr(current_time, 'isoformat') else str(current_time),
            'current_price': float(current_price),
            'predicted_price': float(predicted_price),
            'prediction_time': prediction_time.isoformat() if hasattr(prediction_time, 'isoformat') else str(prediction_time),
            'signal': signal,
            'features_snapshot': features[self.feature_names].iloc[-1].to_dict()
        }
        
        self.prediction_history.append(prediction_record)
        self.total_predictions += 1
        
        return {
            'current_time': current_time,
            'current_price': current_price,
            'predicted_price': predicted_price,
            'prediction_time': prediction_time,
            'price_change': price_change,
            'price_change_pct': price_change_pct,
            'signal': signal,
            'direction': direction,
            'features': features
        }
    
    def verify_and_learn(self):
        """Перевірка минулих прогнозів та навчання на них"""
        if not self.prediction_history:
            return
        
        import pytz
        current_time = datetime.now(pytz.UTC)
        data = self.loader.load_data(self.symbol, period='5d', interval=self.interval)
        features = self.prepare_features(data)
        
        learned_count = 0
        
        for pred in self.prediction_history[:]:
            pred_time = pd.Timestamp(pred['prediction_time'])
            
            # Якщо час прогнозу настав
            if current_time >= pred_time:
                try:
                    # Знаходимо реальну ціну
                    actual_price_idx = data.index.get_indexer([pred_time], method='nearest')[0]
                    actual_price = data['Close'].iloc[actual_price_idx]
                    
                    # Перевірка точності
                    predicted_direction = 'UP' if pred['predicted_price'] > pred['current_price'] else 'DOWN'
                    actual_direction = 'UP' if actual_price > pred['current_price'] else 'DOWN'
                    
                    is_correct = predicted_direction == actual_direction
                    if is_correct:
                        self.correct_predictions += 1
                    
                    # НАВЧАННЯ НА ДОСВІДІ!
                    self.learn_from_experience(features, actual_price)
                    
                    # Збереження досвіду в базу
                    experience_record = {
                        'timestamp': pred['timestamp'],
                        'predicted': float(pred['predicted_price']),
                        'actual': float(actual_price),
                        'correct': is_correct,
                        'error': float(abs(actual_price - pred['predicted_price']))
                    }
                    self.experience_database.append(experience_record)
                    
                    learned_count += 1
                    
                    # Видаляємо перевірений прогноз
                    self.prediction_history.remove(pred)
                    
                except Exception as e:
                    pass
        
        if learned_count > 0:
            accuracy = (self.correct_predictions / self.total_predictions * 100) if self.total_predictions > 0 else 0
            print(f"\n📚 Навчено на {learned_count} нових ситуаціях!")
            print(f"📊 Загальна точність: {accuracy:.1f}% ({self.correct_predictions}/{self.total_predictions})")
            print(f"🧠 Всього ітерацій навчання: {self.total_learning_iterations}")
            print(f"💾 В пам'яті: {len(self.experience_database)} ситуацій")
            
            self.save_experience()
    
    def run_interactive(self):
        """Інтерактивний режим - один прогноз з навчанням"""
        
        print("\n" + "="*70)
        print(" "*10 + "🧠 ІНТЕЛЕКТУАЛЬНА СИСТЕМА З ПАМ'ЯТТЮ")
        print("="*70)
        
        # Перевірка та навчання на минулих прогнозах
        print("\n📚 Перевірка минулих прогнозів...")
        self.verify_and_learn()
        
        # Новий прогноз
        print("\n🔮 Створення прогнозу...")
        prediction = self.make_prediction()
        
        # Виведення результатів
        print("\n" + "="*70)
        print(" "*15 + "📊 ПРОГНОЗ З ВИКОРИСТАННЯМ ДОСВІДУ")
        print("="*70)
        
        print(f"\n⏰ ЗАРАЗ: {prediction['current_time']}")
        print(f"💰 Поточна ціна: {prediction['current_price']:.5f}")
        
        print(f"\n🔮 ПРОГНОЗ НА: {prediction['prediction_time']}")
        print(f"   Прогнозована ціна: {prediction['predicted_price']:.5f}")
        print(f"   Зміна: {prediction['price_change_pct']:+.3f}%")
        print(f"   Напрямок: {prediction['direction']}")
        
        print(f"\n🎯 СИГНАЛ: {prediction['signal']}")
        
        print(f"\n🧠 ДОСВІД СИСТЕМИ:")
        print(f"   Всього прогнозів: {self.total_predictions}")
        if self.total_predictions > 0:
            accuracy = (self.correct_predictions / self.total_predictions) * 100
            print(f"   Точність: {accuracy:.1f}%")
        print(f"   Ітерацій навчання: {self.total_learning_iterations}")
        print(f"   В пам'яті ситуацій: {len(self.experience_database)}")
        
        print("\n" + "="*70)
        
        self.save_experience()


def main():
    """Головна функція"""
    
    print("="*70)
    print("🚀 ІНТЕЛЕКТУАЛЬНА СИСТЕМА З ПАМ'ЯТТЮ")
    print("="*70)
    
    # Введення параметрів
    print("\nВведіть валютну пару:")
    SYMBOL = input("Пара: ").strip().upper() or 'EURUSD=X'
    
    print("\nВведіть таймфрейм (1m, 5m, 15m):")
    INTERVAL = input("Таймфрейм: ").strip().lower() or '5m'
    
    print("\nНа скільки хвилин прогнозувати?:")
    PREDICTION_MINUTES = int(input("Хвилини: ").strip() or 15)
    
    # Створення системи
    system = IntelligentMemorySystem(
        symbol=SYMBOL,
        interval=INTERVAL,
        prediction_minutes=PREDICTION_MINUTES
    )
    
    # Запуск
    system.run_interactive()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Помилка: {e}")
        import traceback
        traceback.print_exc()
    finally:
        input("\nНатисніть Enter...")
