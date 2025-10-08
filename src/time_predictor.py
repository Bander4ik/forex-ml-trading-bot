"""
Модуль для прогнозування ціни на конкретний час у майбутньому
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os


class TimePricePredictor:
    """Клас для прогнозування ціни на конкретний час"""
    
    def __init__(self, prediction_periods=10, model_type='random_forest'):
        """
        Ініціалізація предиктора
        
        Args:
            prediction_periods: Кількість періодів вперед для прогнозу (наприклад, 10 = 50 хвилин на 5-хв графіку)
            model_type: Тип моделі ('random_forest' або 'gradient_boosting')
        """
        self.prediction_periods = prediction_periods
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = None
        
        # Ініціалізація моделі
        if model_type == 'random_forest':
            self.model = RandomForestRegressor(
                n_estimators=200,
                max_depth=15,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            )
        elif model_type == 'gradient_boosting':
            self.model = GradientBoostingRegressor(
                n_estimators=200,
                learning_rate=0.1,
                max_depth=5,
                min_samples_split=5,
                random_state=42
            )
    
    def train(self, features_df, test_size=0.2):
        """
        Навчання моделі для прогнозування майбутньої ціни
        
        Args:
            features_df: DataFrame з ознаками
            test_size: Розмір тестової вибірки
        
        Returns:
            Dict з метриками якості
        """
        print(f"\nНавчання моделі для прогнозування на {self.prediction_periods} періодів вперед...")
        
        # Створення цільової змінної - майбутня ціна
        features_df = features_df.copy()
        features_df['Future_Price'] = features_df['Close'].shift(-self.prediction_periods)
        features_df['Future_Change_Pct'] = (features_df['Future_Price'] / features_df['Close'] - 1) * 100
        
        # Видалення рядків без майбутньої ціни
        features_df = features_df.dropna(subset=['Future_Price'])
        
        if len(features_df) == 0:
            raise ValueError("Недостатньо даних для навчання")
        
        # Підготовка ознак
        exclude_cols = ['Future_Price', 'Future_Change_Pct', 'Target', 'Future_Return', 
                       'Open', 'High', 'Low', 'Close', 'Volume', 'Returns', 'Price_Change']
        feature_cols = [col for col in features_df.columns if col not in exclude_cols]
        self.feature_names = feature_cols
        
        X = features_df[feature_cols].values
        y = features_df['Future_Price'].values
        
        print(f"Кількість зразків: {len(X)}")
        print(f"Кількість ознак: {len(feature_cols)}")
        
        # Розділення на train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, shuffle=False  # shuffle=False для часових рядів
        )
        
        # Нормалізація
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Навчання
        print("Навчання моделі...")
        self.model.fit(X_train_scaled, y_train)
        
        # Прогнозування
        y_pred_train = self.model.predict(X_train_scaled)
        y_pred_test = self.model.predict(X_test_scaled)
        
        # Розрахунок метрик
        train_mae = mean_absolute_error(y_train, y_pred_train)
        test_mae = mean_absolute_error(y_test, y_pred_test)
        train_rmse = np.sqrt(mean_squared_error(y_train, y_pred_train))
        test_rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))
        train_r2 = r2_score(y_train, y_pred_train)
        test_r2 = r2_score(y_test, y_pred_test)
        
        # Розрахунок точності напрямку (вгору/вниз)
        actual_train_direction = (y_train > features_df.iloc[:len(y_train)]['Close'].values).astype(int)
        pred_train_direction = (y_pred_train > features_df.iloc[:len(y_train)]['Close'].values).astype(int)
        train_direction_accuracy = (actual_train_direction == pred_train_direction).mean()
        
        actual_test_direction = (y_test > features_df.iloc[-len(y_test):]['Close'].values).astype(int)
        pred_test_direction = (y_pred_test > features_df.iloc[-len(y_test):]['Close'].values).astype(int)
        test_direction_accuracy = (actual_test_direction == pred_test_direction).mean()
        
        print("\n" + "="*60)
        print("РЕЗУЛЬТАТИ НАВЧАННЯ")
        print("="*60)
        print(f"\nНавчальна вибірка:")
        print(f"  MAE (середня помилка): {train_mae:.5f}")
        print(f"  RMSE: {train_rmse:.5f}")
        print(f"  R²: {train_r2:.4f}")
        print(f"  Точність напрямку: {train_direction_accuracy:.2%}")
        
        print(f"\nТестова вибірка:")
        print(f"  MAE (середня помилка): {test_mae:.5f}")
        print(f"  RMSE: {test_rmse:.5f}")
        print(f"  R²: {test_r2:.4f}")
        print(f"  Точність напрямку: {test_direction_accuracy:.2%}")
        print("="*60)
        
        metrics = {
            'train_mae': train_mae,
            'test_mae': test_mae,
            'train_rmse': train_rmse,
            'test_rmse': test_rmse,
            'train_r2': train_r2,
            'test_r2': test_r2,
            'train_direction_accuracy': train_direction_accuracy,
            'test_direction_accuracy': test_direction_accuracy
        }
        
        return metrics
    
    def predict_future_price(self, features_df, current_time=None):
        """
        Прогнозування майбутньої ціни
        
        Args:
            features_df: DataFrame з ознаками
            current_time: Поточний час (якщо None, береться останній час з даних)
        
        Returns:
            Dict з прогнозом
        """
        if self.model is None:
            raise ValueError("Модель не навчена!")
        
        # Беремо останній рядок
        latest_features = features_df.iloc[[-1]]
        current_price = latest_features['Close'].values[0]
        
        if current_time is None:
            current_time = features_df.index[-1]
        
        # Прогнозування
        X = latest_features[self.feature_names].values
        X_scaled = self.scaler.transform(X)
        predicted_price = self.model.predict(X_scaled)[0]
        
        # Розрахунок зміни
        price_change = predicted_price - current_price
        price_change_pct = (price_change / current_price) * 100
        
        # Визначення напрямку
        if price_change_pct > 0.1:
            direction = "ВГОРУ ⬆️"
            signal = "BUY"
        elif price_change_pct < -0.1:
            direction = "ВНИЗ ⬇️"
            signal = "SELL"
        else:
            direction = "БОКОВИК ➡️"
            signal = "HOLD"
        
        # Розрахунок часу прогнозу
        # Визначаємо інтервал між барами
        if len(features_df) > 1:
            time_diff = features_df.index[-1] - features_df.index[-2]
            prediction_time = current_time + (time_diff * self.prediction_periods)
        else:
            prediction_time = current_time
        
        return {
            'current_time': current_time,
            'current_price': current_price,
            'prediction_time': prediction_time,
            'predicted_price': predicted_price,
            'price_change': price_change,
            'price_change_pct': price_change_pct,
            'direction': direction,
            'signal': signal,
            'periods_ahead': self.prediction_periods
        }
    
    def save_model(self, filepath='models/time_predictor.pkl'):
        """Збереження моделі"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'prediction_periods': self.prediction_periods,
            'model_type': self.model_type
        }
        
        joblib.dump(model_data, filepath)
        print(f"Модель збережена: {filepath}")
    
    def load_model(self, filepath='models/time_predictor.pkl'):
        """Завантаження моделі"""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Файл моделі не знайдено: {filepath}")
        
        model_data = joblib.load(filepath)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.prediction_periods = model_data['prediction_periods']
        self.model_type = model_data.get('model_type', 'random_forest')
        
        print(f"Модель завантажена: {filepath}")


if __name__ == "__main__":
    from data_loader import ForexDataLoader
    from feature_engineering import FeatureEngineer
    
    # Завантаження даних
    loader = ForexDataLoader()
    data = loader.load_data('EURUSD=X', period='1mo', interval='5m')
    
    # Створення ознак
    engineer = FeatureEngineer()
    features_df = engineer.create_features(data)
    
    # Навчання моделі (прогноз на 10 періодів = 50 хвилин)
    predictor = TimePricePredictor(prediction_periods=10)
    metrics = predictor.train(features_df)
    
    # Прогноз
    prediction = predictor.predict_future_price(features_df)
    
    print("\n" + "="*60)
    print("ПРОГНОЗ ЦІНИ")
    print("="*60)
    print(f"Поточний час: {prediction['current_time']}")
    print(f"Поточна ціна: {prediction['current_price']:.5f}")
    print(f"\nПрогноз на: {prediction['prediction_time']}")
    print(f"Прогнозована ціна: {prediction['predicted_price']:.5f}")
    print(f"Зміна: {prediction['price_change']:+.5f} ({prediction['price_change_pct']:+.2f}%)")
    print(f"\nНапрямок: {prediction['direction']}")
    print(f"Сигнал: {prediction['signal']}")
    print("="*60)
