"""
Модуль для генерації торгових сигналів
"""
import numpy as np
import pandas as pd
from datetime import datetime


class SignalGenerator:
    """Клас для генерації торгових сигналів на основі моделі ML"""
    
    def __init__(self, model, confidence_threshold=0.6):
        """
        Ініціалізація генератора сигналів
        
        Args:
            model: Навчена модель TradingModel
            confidence_threshold: Поріг впевненості для генерації сигналу (0-1)
        """
        self.model = model
        self.confidence_threshold = confidence_threshold
        self.signal_history = []
    
    def generate_signal(self, features_df, return_confidence=False):
        """
        Генерація торгового сигналу для останнього бару
        
        Args:
            features_df: DataFrame з ознаками
            return_confidence: Чи повертати рівень впевненості
        
        Returns:
            String: 'BUY', 'SELL' або 'HOLD'
            Або tuple (signal, confidence) якщо return_confidence=True
        """
        # Беремо останній рядок
        latest_features = features_df.iloc[[-1]]
        
        # Прогнозування
        prediction = self.model.predict(latest_features)[0]
        probabilities = self.model.predict_proba(latest_features)[0]
        
        # Визначення класу з найвищою ймовірністю
        max_prob = np.max(probabilities)
        
        # Маппінг прогнозів на сигнали
        signal_map = {-1: 'SELL', 0: 'HOLD', 1: 'BUY'}
        signal = signal_map[prediction]
        
        # Якщо впевненість нижча за поріг, повертаємо HOLD
        if max_prob < self.confidence_threshold:
            signal = 'HOLD'
        
        # Збереження в історію
        self.signal_history.append({
            'timestamp': datetime.now(),
            'signal': signal,
            'confidence': max_prob,
            'probabilities': {
                'SELL': probabilities[0],
                'HOLD': probabilities[1],
                'BUY': probabilities[2]
            }
        })
        
        if return_confidence:
            return signal, max_prob
        
        return signal
    
    def generate_signals_batch(self, features_df):
        """
        Генерація сигналів для всього DataFrame
        
        Args:
            features_df: DataFrame з ознаками
        
        Returns:
            DataFrame з сигналами та ймовірностями
        """
        predictions = self.model.predict(features_df)
        probabilities = self.model.predict_proba(features_df)
        
        # Створення DataFrame з результатами
        results = pd.DataFrame(index=features_df.index)
        results['Prediction'] = predictions
        results['Signal'] = results['Prediction'].map({-1: 'SELL', 0: 'HOLD', 1: 'BUY'})
        
        results['Prob_SELL'] = probabilities[:, 0]
        results['Prob_HOLD'] = probabilities[:, 1]
        results['Prob_BUY'] = probabilities[:, 2]
        results['Confidence'] = np.max(probabilities, axis=1)
        
        # Застосування порогу впевненості
        results.loc[results['Confidence'] < self.confidence_threshold, 'Signal'] = 'HOLD'
        
        return results
    
    def get_detailed_signal(self, features_df):
        """
        Отримання детальної інформації про сигнал
        
        Args:
            features_df: DataFrame з ознаками
        
        Returns:
            Dict з детальною інформацією
        """
        latest_features = features_df.iloc[[-1]]
        
        prediction = self.model.predict(latest_features)[0]
        probabilities = self.model.predict_proba(latest_features)[0]
        
        signal_map = {-1: 'SELL', 0: 'HOLD', 1: 'BUY'}
        signal = signal_map[prediction]
        
        max_prob = np.max(probabilities)
        
        if max_prob < self.confidence_threshold:
            signal = 'HOLD'
        
        # Отримання важливих ознак
        top_features = None
        if self.model.feature_importance is not None:
            top_features = self.model.feature_importance.head(10).to_dict('records')
        
        return {
            'signal': signal,
            'confidence': float(max_prob),
            'probabilities': {
                'SELL': float(probabilities[0]),
                'HOLD': float(probabilities[1]),
                'BUY': float(probabilities[2])
            },
            'raw_prediction': int(prediction),
            'timestamp': datetime.now().isoformat(),
            'top_features': top_features
        }
    
    def get_signal_strength(self, features_df):
        """
        Оцінка сили сигналу (0-100)
        
        Args:
            features_df: DataFrame з ознаками
        
        Returns:
            Float: Сила сигналу від 0 до 100
        """
        latest_features = features_df.iloc[[-1]]
        probabilities = self.model.predict_proba(latest_features)[0]
        
        # Сила = максимальна ймовірність * 100
        strength = np.max(probabilities) * 100
        
        return strength
    
    def get_signal_history(self, n=10):
        """
        Отримання історії сигналів
        
        Args:
            n: Кількість останніх сигналів
        
        Returns:
            List з останніми сигналами
        """
        return self.signal_history[-n:]
    
    def clear_history(self):
        """Очищення історії сигналів"""
        self.signal_history = []


class TradingStrategy:
    """Клас для реалізації торгової стратегії на основі сигналів"""
    
    def __init__(self, signal_generator, risk_per_trade=0.02, max_positions=3):
        """
        Ініціалізація стратегії
        
        Args:
            signal_generator: Екземпляр SignalGenerator
            risk_per_trade: Ризик на угоду (частка капіталу)
            max_positions: Максимальна кількість відкритих позицій
        """
        self.signal_generator = signal_generator
        self.risk_per_trade = risk_per_trade
        self.max_positions = max_positions
        self.open_positions = []
    
    def should_enter_trade(self, features_df, min_confidence=0.7):
        """
        Визначення, чи варто входити в угоду
        
        Args:
            features_df: DataFrame з ознаками
            min_confidence: Мінімальна впевненість для входу
        
        Returns:
            Tuple (should_enter, signal, confidence)
        """
        signal, confidence = self.signal_generator.generate_signal(
            features_df, return_confidence=True
        )
        
        # Перевірка умов входу
        should_enter = (
            signal in ['BUY', 'SELL'] and
            confidence >= min_confidence and
            len(self.open_positions) < self.max_positions
        )
        
        return should_enter, signal, confidence
    
    def calculate_position_size(self, capital, entry_price, stop_loss_pct=0.02):
        """
        Розрахунок розміру позиції на основі ризик-менеджменту
        
        Args:
            capital: Доступний капітал
            entry_price: Ціна входу
            stop_loss_pct: Відсоток стоп-лосу
        
        Returns:
            Float: Розмір позиції
        """
        risk_amount = capital * self.risk_per_trade
        position_size = risk_amount / (entry_price * stop_loss_pct)
        
        return position_size
    
    def calculate_stop_loss_take_profit(self, entry_price, signal, atr, risk_reward_ratio=2):
        """
        Розрахунок рівнів стоп-лосу та тейк-профіту
        
        Args:
            entry_price: Ціна входу
            signal: Сигнал ('BUY' або 'SELL')
            atr: Average True Range (волатильність)
            risk_reward_ratio: Співвідношення ризик/прибуток
        
        Returns:
            Tuple (stop_loss, take_profit)
        """
        # Використовуємо ATR для динамічного розрахунку
        stop_distance = atr * 2
        take_profit_distance = stop_distance * risk_reward_ratio
        
        if signal == 'BUY':
            stop_loss = entry_price - stop_distance
            take_profit = entry_price + take_profit_distance
        else:  # SELL
            stop_loss = entry_price + stop_distance
            take_profit = entry_price - take_profit_distance
        
        return stop_loss, take_profit


if __name__ == "__main__":
    from data_loader import ForexDataLoader
    from feature_engineering import FeatureEngineer
    from model import TradingModel
    
    # Завантаження даних
    loader = ForexDataLoader()
    data = loader.load_data('EURUSD=X', period='6mo', interval='1h')
    
    # Створення ознак
    engineer = FeatureEngineer()
    features_df = engineer.create_features(data)
    
    # Завантаження моделі
    model = TradingModel()
    try:
        model.load_model('models/forex_model.pkl')
    except FileNotFoundError:
        print("Модель не знайдена. Навчання нової моделі...")
        model.train(features_df)
        model.save_model('models/forex_model.pkl')
    
    # Генерація сигналів
    generator = SignalGenerator(model, confidence_threshold=0.6)
    
    # Сигнал для останнього бару
    signal = generator.generate_signal(features_df)
    print(f"\nПоточний сигнал: {signal}")
    
    # Детальна інформація
    detailed = generator.get_detailed_signal(features_df)
    print(f"\nДетальна інформація:")
    print(f"Сигнал: {detailed['signal']}")
    print(f"Впевненість: {detailed['confidence']:.2%}")
    print(f"Ймовірності: BUY={detailed['probabilities']['BUY']:.2%}, "
          f"HOLD={detailed['probabilities']['HOLD']:.2%}, "
          f"SELL={detailed['probabilities']['SELL']:.2%}")
    
    # Генерація сигналів для всього датасету
    signals_df = generator.generate_signals_batch(features_df)
    print(f"\nРозподіл сигналів:")
    print(signals_df['Signal'].value_counts())
